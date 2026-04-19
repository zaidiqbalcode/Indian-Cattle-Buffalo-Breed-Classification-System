import os
import time
from datetime import datetime
from typing import Dict, List, Optional
import json
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.models.schemas import BreedInfo

# Database setup
DATABASE_URL = "sqlite:///./breed_classifier.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class PredictionLog(Base):
    """Database model for prediction logs."""
    __tablename__ = "prediction_logs"
    
    id = Column(String, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    predicted_breed = Column(String, index=True)
    confidence = Column(Float)
    processing_time = Column(Float)
    image_hash = Column(String, index=True)
    top_k_results = Column(Text)  # JSON string
    confidence_met = Column(Boolean)


class BreedMetadata(Base):
    """Database model for breed metadata."""
    __tablename__ = "breed_metadata"
    
    name = Column(String, primary_key=True, index=True)
    type = Column(String, index=True)  # cattle or buffalo
    origin = Column(String)
    description = Column(Text)
    primary_use = Column(String)  # dairy, draft, dual_purpose
    characteristics = Column(Text)  # JSON string
    average_weight_male = Column(Float, nullable=True)
    average_weight_female = Column(Float, nullable=True)
    milk_yield = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DatabaseService:
    """Service for database operations."""
    
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
        self._ensure_tables()
        self._populate_breed_data()
    
    def _ensure_tables(self):
        """Create database tables if they don't exist."""
        Base.metadata.create_all(bind=engine)
    
    def get_db(self) -> Session:
        """Get database session."""
        db = SessionLocal()
        try:
            return db
        finally:
            pass  # Don't close here, let the caller handle it
    
    def log_prediction(self, prediction_id: str, breed: str, confidence: float,
                      processing_time: float, image_hash: str, 
                      top_k_results: List[Dict], confidence_met: bool):
        """Log a prediction to the database."""
        db = self.get_db()
        try:
            log_entry = PredictionLog(
                id=prediction_id,
                predicted_breed=breed,
                confidence=confidence,
                processing_time=processing_time,
                image_hash=image_hash,
                top_k_results=json.dumps(top_k_results),
                confidence_met=confidence_met
            )
            db.add(log_entry)
            db.commit()
        finally:
            db.close()
    
    def get_prediction_stats(self) -> Dict:
        """Get prediction statistics from database."""
        db = self.get_db()
        try:
            # Total predictions
            total = db.query(PredictionLog).count()
            
            # Predictions today
            today = datetime.now().date()
            today_count = db.query(PredictionLog).filter(
                PredictionLog.timestamp >= today
            ).count()
            
            # Most predicted breed
            most_predicted = db.query(PredictionLog.predicted_breed)\
                              .group_by(PredictionLog.predicted_breed)\
                              .order_by(db.func.count(PredictionLog.predicted_breed).desc())\
                              .first()
            
            # Average confidence and processing time
            avg_stats = db.query(
                db.func.avg(PredictionLog.confidence).label('avg_confidence'),
                db.func.avg(PredictionLog.processing_time).label('avg_processing_time')
            ).first()
            
            return {
                'total_predictions': total,
                'predictions_today': today_count,
                'most_predicted_breed': most_predicted[0] if most_predicted else None,
                'average_confidence': float(avg_stats.avg_confidence or 0),
                'average_processing_time': float(avg_stats.avg_processing_time or 0)
            }
        finally:
            db.close()
    
    def get_breed_prediction_counts(self) -> Dict[str, int]:
        """Get prediction counts per breed."""
        db = self.get_db()
        try:
            results = db.query(
                PredictionLog.predicted_breed,
                db.func.count(PredictionLog.predicted_breed).label('count')
            ).group_by(PredictionLog.predicted_breed).all()
            
            return {breed: count for breed, count in results}
        finally:
            db.close()
    
    def add_breed_metadata(self, breed_info: BreedInfo):
        """Add or update breed metadata."""
        db = self.get_db()
        try:
            # Check if breed exists
            existing = db.query(BreedMetadata).filter(BreedMetadata.name == breed_info.name).first()
            
            if existing:
                # Update existing
                existing.type = breed_info.type
                existing.origin = breed_info.origin
                existing.description = breed_info.description
                existing.primary_use = breed_info.primary_use
                existing.characteristics = json.dumps(breed_info.characteristics)
                existing.milk_yield = breed_info.milk_yield
                existing.image_url = breed_info.image_url
                existing.updated_at = datetime.utcnow()
                
                if breed_info.average_weight:
                    existing.average_weight_male = breed_info.average_weight.get('male')
                    existing.average_weight_female = breed_info.average_weight.get('female')
            else:
                # Create new
                new_breed = BreedMetadata(
                    name=breed_info.name,
                    type=breed_info.type,
                    origin=breed_info.origin,
                    description=breed_info.description,
                    primary_use=breed_info.primary_use,
                    characteristics=json.dumps(breed_info.characteristics),
                    milk_yield=breed_info.milk_yield,
                    image_url=breed_info.image_url
                )
                
                if breed_info.average_weight:
                    new_breed.average_weight_male = breed_info.average_weight.get('male')
                    new_breed.average_weight_female = breed_info.average_weight.get('female')
                
                db.add(new_breed)
            
            db.commit()
        finally:
            db.close()
    
    def get_breed_metadata(self, breed_name: str) -> Optional[BreedInfo]:
        """Get breed metadata by name."""
        db = self.get_db()
        try:
            breed = db.query(BreedMetadata).filter(BreedMetadata.name == breed_name).first()
            if not breed:
                return None
            
            # Parse characteristics
            characteristics = []
            try:
                characteristics = json.loads(breed.characteristics) if breed.characteristics else []
            except:
                characteristics = []
            
            # Parse average weight
            average_weight = None
            if breed.average_weight_male or breed.average_weight_female:
                average_weight = {}
                if breed.average_weight_male:
                    average_weight['male'] = breed.average_weight_male
                if breed.average_weight_female:
                    average_weight['female'] = breed.average_weight_female
            
            return BreedInfo(
                name=breed.name,
                type=breed.type,
                origin=breed.origin,
                description=breed.description,
                primary_use=breed.primary_use,
                characteristics=characteristics,
                average_weight=average_weight,
                milk_yield=breed.milk_yield,
                image_url=breed.image_url
            )
        finally:
            db.close()
    
    def get_all_breeds_metadata(self) -> List[BreedInfo]:
        """Get all breed metadata."""
        db = self.get_db()
        try:
            breeds = db.query(BreedMetadata).all()
            result = []
            
            for breed in breeds:
                # Parse characteristics
                characteristics = []
                try:
                    characteristics = json.loads(breed.characteristics) if breed.characteristics else []
                except:
                    characteristics = []
                
                # Parse average weight
                average_weight = None
                if breed.average_weight_male or breed.average_weight_female:
                    average_weight = {}
                    if breed.average_weight_male:
                        average_weight['male'] = breed.average_weight_male
                    if breed.average_weight_female:
                        average_weight['female'] = breed.average_weight_female
                
                breed_info = BreedInfo(
                    name=breed.name,
                    type=breed.type,
                    origin=breed.origin,
                    description=breed.description,
                    primary_use=breed.primary_use,
                    characteristics=characteristics,
                    average_weight=average_weight,
                    milk_yield=breed.milk_yield,
                    image_url=breed.image_url
                )
                result.append(breed_info)
            
            return result
        finally:
            db.close()
    
    def _populate_breed_data(self):
        """Populate initial breed data if database is empty."""
        db = self.get_db()
        try:
            # Check if we have any breed data
            count = db.query(BreedMetadata).count()
            if count > 0:
                return  # Data already exists
            
            # Define initial breed data
            initial_breeds = self._get_initial_breed_data()
            
            for breed_data in initial_breeds:
                breed_info = BreedInfo(**breed_data)
                self.add_breed_metadata(breed_info)
            
            print(f"Populated database with {len(initial_breeds)} breed records")
        finally:
            db.close()
    
    def _get_initial_breed_data(self) -> List[Dict]:
        """Get initial breed data."""
        return [
            {
                "name": "Gir",
                "type": "cattle",
                "origin": "Gujarat, India",
                "description": "The Gir is one of the principal Zebu breeds originating in India. It is a hardy breed known for its distinctive appearance and good milk production.",
                "primary_use": "dairy",
                "characteristics": ["Heat tolerant", "Disease resistant", "Good milk producer", "Docile temperament"],
                "average_weight": {"male": 550.0, "female": 385.0},
                "milk_yield": "10-12 liters per day"
            },
            {
                "name": "Holstein_Friesian",
                "type": "cattle",
                "origin": "Netherlands/Germany",
                "description": "Holstein Friesian is a breed of dairy cattle that originated in the Dutch provinces of North Holland and Friesland. Known for high milk production.",
                "primary_use": "dairy",
                "characteristics": ["High milk yield", "Large size", "Black and white markings", "Efficient feed conversion"],
                "average_weight": {"male": 900.0, "female": 680.0},
                "milk_yield": "25-30 liters per day"
            },
            {
                "name": "Jersey",
                "type": "cattle",
                "origin": "Jersey Island",
                "description": "Jersey cattle are a British breed of small dairy cattle. They are known for their rich, high-butterfat milk.",
                "primary_use": "dairy",
                "characteristics": ["High butterfat content", "Small size", "Efficient grazer", "Hardy"],
                "average_weight": {"male": 540.0, "female": 360.0},
                "milk_yield": "15-20 liters per day"
            },
            {
                "name": "Murrah",
                "type": "buffalo",
                "origin": "Haryana, India",
                "description": "The Murrah buffalo is a breed of water buffalo mainly kept for milk production. It is the most productive buffalo breed in the world.",
                "primary_use": "dairy",
                "characteristics": ["High milk yield", "Heat tolerant", "Disease resistant", "Long lactation period"],
                "average_weight": {"male": 550.0, "female": 450.0},
                "milk_yield": "12-18 liters per day"
            },
            {
                "name": "Sahiwal",
                "type": "cattle",
                "origin": "Punjab, Pakistan/India",
                "description": "Sahiwal is a zebu dairy breed of cattle that originated in the Sahiwal district of Punjab. Known for good milk production in tropical conditions.",
                "primary_use": "dairy",
                "characteristics": ["Heat tolerant", "Tick resistant", "Good milk producer", "Hardy"],
                "average_weight": {"male": 400.0, "female": 300.0},
                "milk_yield": "8-12 liters per day"
            }
            # Add more breeds as needed
        ]


# Global database service instance
db_service = DatabaseService()


def get_db_service() -> DatabaseService:
    """Get the global database service instance."""
    return db_service