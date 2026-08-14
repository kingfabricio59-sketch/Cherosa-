from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True, index=True)
    password = Column(String)
    rol = Column(String, default="VENDEDORA")  # ADMIN o VENDEDORA

class Perfume(Base):
    __tablename__ = "perfumes"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, unique=True, index=True)
    nombre = Column(String)
    marca = Column(String)
    tamaño = Column(String)  # Ej: 50ml, 100ml, 200ml
    tipo = Column(String)    # Ej: EDP, EDT, Body Splash
    notas = Column(String, nullable=True) # Ej: Floral, Dulce, Amaderado
    precio_venta = Column(Float)
    stock_actual = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=2)
    imagen_url = Column(String, nullable=True)

class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    telefono = Column(String, nullable=True)
    cumpleaños = Column(String, nullable=True) # Para enviar promos

class Venta(Base):
    __tablename__ = "ventas"
    id = Column(Integer, primary_key=True, index=True)
    fecha = Column(DateTime, default=datetime.utcnow)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    vendedor_nombre = Column(String)
    metodo_pago = Column(String) # Efectivo, Tarjeta, PIX
    total = Column(Float)

    cliente = relationship("Cliente")
