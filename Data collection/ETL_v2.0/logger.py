import logging
from datetime import datetime
from typing import List, Optional

class LoggerClass:
    """Centralized logger utility class"""
    
    _initialized = False
    _default_handlers = None
    
    @classmethod
    def initialize(cls, handlers: Optional[List[logging.Handler]] = None):
        """Initialize logging configuration once"""
        if not cls._initialized:
            # Set up default handlers if none provided
            if not handlers:
                handlers = [
                    logging.FileHandler('application.log'),
                    logging.StreamHandler()
                ]
            
            # Configure root logger
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=handlers
            )
            
            cls._default_handlers = handlers
            cls._initialized = True
    
    @classmethod
    def get_logger(cls, name: str, handlers: Optional[List[logging.Handler]] = None) -> logging.Logger:
        """Get a logger for the specified name with optional custom handlers"""
        # Initialize with default handlers if not already done
        if not cls._initialized:
            cls.initialize(handlers)
        
        # Get the logger
        logger = logging.getLogger(name)
        
        # Add custom handlers if provided and not already added
        if handlers and not logger.handlers:
            for handler in handlers:
                logger.addHandler(handler)
        
        return logger
    
    def setup_logger(self, handlers: List[logging.Handler]) -> logging.Logger:
        """Legacy method for backward compatibility"""
        return self.get_logger(self.__class__.__name__, handlers)