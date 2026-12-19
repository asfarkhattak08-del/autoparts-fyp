from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Part(Base):
    __tablename__ = "parts"

    part_id = Column(Integer, primary_key=True, index=True)
    part_name = Column(String(150), unique=True, nullable=False)
    part_number = Column(String(50))
    brand = Column(String(100))
    category = Column(String(100))
    description = Column(Text)

    images = relationship("ReferenceImage", back_populates="part")


class ReferenceImage(Base):
    __tablename__ = "reference_images"

    image_id = Column(Integer, primary_key=True, index=True)
    part_id = Column(Integer, ForeignKey("parts.part_id"), nullable=False)
    file_path = Column(String(300), nullable=False)
    view_angle = Column(String(50))
    embedding_index = Column(Integer)

    part = relationship("Part", back_populates="images")
