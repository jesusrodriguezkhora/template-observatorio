from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, ControlColumns, hex_color, max_length


class Tema(ControlColumns, Base):
    __tablename__ = "temas"
    __table_args__ = (
        max_length("id", 10),
        max_length("titulo", 200),
        hex_color("color1"),
        hex_color("color2"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    color1: Mapped[str | None]
    color2: Mapped[str | None]


class Subtema(ControlColumns, Base):
    __tablename__ = "subtemas"
    __table_args__ = (max_length("id", 10), max_length("titulo", 200))

    id: Mapped[str] = mapped_column(String, primary_key=True)
    id_tema: Mapped[str] = mapped_column(
        ForeignKey("temas.id", ondelete="RESTRICT"), index=True
    )
    titulo: Mapped[str]


class Aue(ControlColumns, Base):
    __tablename__ = "aue"
    __table_args__ = (max_length("id", 10), max_length("descripcion", 300))

    id: Mapped[str] = mapped_column(String, primary_key=True)
    descripcion: Mapped[str]


class ObjetivoDnsh(ControlColumns, Base):
    __tablename__ = "objetivos_dnsh"
    __table_args__ = (
        max_length("id", 10),
        max_length("titulo", 200),
        max_length("etiqueta", 50),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    etiqueta: Mapped[str]


class DocumentoDnsh(ControlColumns, Base):
    __tablename__ = "documentos_dnsh"
    __table_args__ = (max_length("id", 10), max_length("titulo", 300))

    id: Mapped[str] = mapped_column(String, primary_key=True)
    id_objetivo: Mapped[str] = mapped_column(
        ForeignKey("objetivos_dnsh.id", ondelete="RESTRICT"), index=True
    )
    titulo: Mapped[str]


class TipoIijj(ControlColumns, Base):
    __tablename__ = "tipos_iijj"
    __table_args__ = (
        max_length("id", 10),
        max_length("titulo", 100),
        hex_color("color"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    color: Mapped[str | None]


class EstadoActuacion(ControlColumns, Base):
    __tablename__ = "estados_actuacion"
    __table_args__ = (
        max_length("id", 10),
        max_length("titulo", 50),
        hex_color("color"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    color: Mapped[str | None]


class EstadoIijj(ControlColumns, Base):
    __tablename__ = "estados_iijj"
    __table_args__ = (
        max_length("id", 10),
        max_length("titulo", 50),
        hex_color("color"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str]
    color: Mapped[str | None]


class Convocatoria(ControlColumns, Base):
    __tablename__ = "convocatorias"
    __table_args__ = (max_length("id", 50),)

    id: Mapped[str] = mapped_column(String, primary_key=True)