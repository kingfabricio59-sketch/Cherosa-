import os
from datetime import datetime, timedelta
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import JWTError, jwt
from pydantic import BaseModel

import models
from database import engine, get_db, SessionLocal

# ================= SEGURIDAD Y CONFIGURACIÓN =================
SECRET_KEY = "cherosa_boutique_vip_2026"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login")

# ================= ESQUEMAS (Para recibir y enviar datos) =================
class LoginRequest(BaseModel):
    nombre: str
    password: str

class PerfumeBase(BaseModel):
    sku: str
    nombre: str
    marca: str
    tamaño: str
    tipo: str
    notas: Optional[str] = None
    precio_venta: float
    stock_actual: int = 0
    stock_minimo: int = 2
    imagen_url: Optional[str] = None

class PerfumeOut(PerfumeBase):
    id: int
    class Config:
        from_attributes = True
# ================= INICIALIZACIÓN AUTOMÁTICA =================
def inicializar_db():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Buscamos las variables en Railway. Si por algún motivo no están, usa "Cherosa" y "admin123" por seguridad.
        admin_user = os.getenv("ADMIN_USER", "Cherosa")
        admin_pass = os.getenv("ADMIN_PASS", "admin123")

        admin = db.query(models.Usuario).filter(models.Usuario.nombre == admin_user).first()
        
        if not admin:
            admin = models.Usuario(
                nombre=admin_user,
                password=pwd_context.hash(admin_pass),
                rol="ADMIN"
            )
            db.add(admin)
        else:
            # Si el usuario ya existe pero cambiaste la clave en Railway, la actualiza automáticamente
            admin.password = pwd_context.hash(admin_pass)
            admin.rol = "ADMIN"
            
        db.commit()
    finally:
        db.close()
# ================= RUTAS / ENDPOINTS =================

# 1. Cargar la página web hermosa
@app.get("/")
def leer_frontend():
    ruta = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(ruta):
        return FileResponse(ruta)
    return {"error": "Falta el archivo index.html. ¡Ya casi lo tenemos!"}

# 2. Iniciar sesión
@app.post("/api/login")
def login(creds: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.nombre == creds.nombre).first()
    if not usuario or not pwd_context.verify(creds.password, usuario.password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    
    expire = datetime.utcnow() + timedelta(hours=12)
    token = jwt.encode({"sub": usuario.nombre, "rol": usuario.rol, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer", "rol": usuario.rol, "nombre": usuario.nombre}

# 3. Obtener el catálogo de perfumes
@app.get("/api/perfumes", response_model=List[PerfumeOut])
def obtener_perfumes(db: Session = Depends(get_db)):
    return db.query(models.Perfume).all()

# 4. Agregar un nuevo perfume
@app.post("/api/perfumes", response_model=PerfumeOut)
def crear_perfume(perfume: PerfumeBase, db: Session = Depends(get_db)):
    nuevo = models.Perfume(**perfume.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo
