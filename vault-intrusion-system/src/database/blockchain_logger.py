import hashlib
import json
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import BlockchainLog, Base
from loguru import logger


class BlockchainLogger:
    def __init__(self, config):
        self.config = config
        if config['database']['blockchain_logging']:
            self.engine = create_engine(config['database']['connection_string'])
            self.Session = sessionmaker(bind=self.engine)
            self.create_tables()
        else:
            self.engine = None
            self.Session = None

    def create_tables(self):
        """Create blockchain logging tables"""
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Blockchain logging tables created/verified")
        except Exception as e:
            logger.error(f"Blockchain table creation failed: {e}")

    def calculate_hash(self, index, previous_hash, timestamp, event_data, nonce):
        """Calculate SHA256 hash for a block"""
        value = f"{index}{previous_hash}{timestamp}{event_data}{nonce}".encode()
        return hashlib.sha256(value).hexdigest()

    def create_genesis_block(self):
        """Create the first block in the chain"""
        if not self.Session:
            return

        session = self.Session()
        try:
            # Check if genesis block already exists
            existing = session.query(BlockchainLog).first()
            if existing:
                return

            # Create genesis block
            timestamp = datetime.utcnow()
            event_data = json.dumps({"type": "genesis", "message": "Initial block"})
            nonce = 0
            current_hash = self.calculate_hash(0, "0", timestamp.isoformat(), event_data, nonce)

            genesis_block = BlockchainLog(
                previous_hash="0",
                current_hash=current_hash,
                timestamp=timestamp,
                event_data=event_data,
                nonce=nonce
            )

            session.add(genesis_block)
            session.commit()
            logger.info("Genesis block created")

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to create genesis block: {e}")
        finally:
            session.close()

    def add_block(self, event_data):
        """Add a new block to the blockchain"""
        if not self.Session:
            return None

        session = self.Session()
        try:
            # Get the last block
            last_block = session.query(BlockchainLog).order_by(BlockchainLog.id.desc()).first()

            if not last_block:
                self.create_genesis_block()
                last_block = session.query(BlockchainLog).order_by(BlockchainLog.id.desc()).first()

            index = last_block.id + 1
            previous_hash = last_block.current_hash
            timestamp = datetime.utcnow()

            # Simple proof-of-work (for demonstration)
            nonce = 0
            current_hash = self.calculate_hash(index, previous_hash, timestamp.isoformat(), event_data, nonce)

            # In a real blockchain, you'd have a proper mining process here
            # For this demo, we'll use a simple approach

            block = BlockchainLog(
                previous_hash=previous_hash,
                current_hash=current_hash,
                timestamp=timestamp,
                event_data=event_data,
                nonce=nonce
            )

            session.add(block)
            session.commit()
            logger.debug(f"Block added to blockchain: {current_hash[:16]}...")
            return block.id

        except Exception as e:
            session.rollback()
            logger.error(f"Failed to add block to blockchain: {e}")
            return None
        finally:
            session.close()

    def verify_chain_integrity(self):
        """Verify the integrity of the blockchain"""
        if not self.Session:
            return True

        session = self.Session()
        try:
            blocks = session.query(BlockchainLog).order_by(BlockchainLog.id).all()

            if not blocks:
                return True

            # Verify genesis block
            genesis = blocks[0]
            expected_hash = self.calculate_hash(
                0, "0", genesis.timestamp.isoformat(), genesis.event_data, genesis.nonce
            )
            if genesis.current_hash != expected_hash:
                logger.error("Genesis block hash mismatch")
                return False

            # Verify subsequent blocks
            for i in range(1, len(blocks)):
                current_block = blocks[i]
                previous_block = blocks[i - 1]

                # Verify previous hash reference
                if current_block.previous_hash != previous_block.current_hash:
                    logger.error(f"Block {current_block.id} has invalid previous hash")
                    return False

                # Verify current block hash
                expected_hash = self.calculate_hash(
                    current_block.id,
                    current_block.previous_hash,
                    current_block.timestamp.isoformat(),
                    current_block.event_data,
                    current_block.nonce
                )
                if current_block.current_hash != expected_hash:
                    logger.error(f"Block {current_block.id} has invalid hash")
                    return False

            logger.info("Blockchain integrity verified")
            return True

        except Exception as e:
            logger.error(f"Blockchain verification failed: {e}")
            return False
        finally:
            session.close()

    def log_security_event(self, event_type, details):
        """Log a security event to the blockchain"""
        event_data = json.dumps({
            "type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        })

        return self.add_block(event_data)

    def get_chain_length(self):
        """Get the length of the blockchain"""
        if not self.Session:
            return 0

        session = self.Session()
        try:
            return session.query(BlockchainLog).count()
        except Exception as e:
            logger.error(f"Failed to get chain length: {e}")
            return 0
        finally:
            session.close()