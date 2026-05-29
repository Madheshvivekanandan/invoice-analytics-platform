from datetime import datetime, date
from typing import Optional
from sqlalchemy import (
    Column, Integer, String, Text, Numeric, Date, DateTime,
    ForeignKey, ARRAY, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Vendor(Base):
    __tablename__ = "vendors"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    name       = Column(String(255), nullable=False, unique=True, index=True)
    tax_id     = Column(String(100))
    address    = Column(Text)
    iban       = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    invoices = relationship("Invoice", back_populates="vendor")

    def __repr__(self):
        return f"<Vendor name={self.name}>"


class Invoice(Base):
    __tablename__ = "invoices"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    vendor_id      = Column(Integer, ForeignKey("vendors.id", ondelete="SET NULL"), index=True)
    invoice_number = Column(String(100), index=True)
    invoice_date   = Column(Date, index=True)
    due_date       = Column(Date)
    currency       = Column(String(10), default="USD")
    total_amount   = Column(Numeric(12, 2))
    tax_amount     = Column(Numeric(12, 2))
    subtotal       = Column(Numeric(12, 2))
    payment_terms  = Column(String(255))
    po_number      = Column(String(100))
    status         = Column(String(50), default="pending", index=True)
    file_path      = Column(Text)
    file_name      = Column(String(255))
    created_at     = Column(DateTime, server_default=func.now())
    updated_at     = Column(DateTime, server_default=func.now(), onupdate=func.now())

    vendor     = relationship("Vendor", back_populates="invoices")
    line_items = relationship("InvoiceLineItem", back_populates="invoice", cascade="all, delete-orphan")
    proc_logs  = relationship("ProcessingLog", back_populates="invoice")
    extraction = relationship("ExtractionResult", back_populates="invoice", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Invoice #{self.invoice_number}>"


class InvoiceLineItem(Base):
    __tablename__ = "invoice_line_items"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id  = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), index=True, nullable=False)
    description = Column(Text)
    quantity    = Column(Numeric(10, 3))
    unit        = Column(String(50))
    unit_price  = Column(Numeric(12, 2))
    net_worth   = Column(Numeric(12, 2))
    vat_rate    = Column(String(20))
    gross_worth = Column(Numeric(12, 2))
    created_at  = Column(DateTime, server_default=func.now())

    invoice = relationship("Invoice", back_populates="line_items")

    def __repr__(self):
        return f"<LineItem {self.description[:30]}>"


class ProcessingLog(Base):
    __tablename__ = "processing_logs"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id  = Column(Integer, ForeignKey("invoices.id", ondelete="SET NULL"), index=True)
    file_name   = Column(String(255))
    stage       = Column(String(50))   # upload / parsing / extraction / storage / complete
    status      = Column(String(50), index=True)  # started / success / failed
    message     = Column(Text)
    duration_ms = Column(Integer)
    created_at  = Column(DateTime, server_default=func.now())

    invoice = relationship("Invoice", back_populates="proc_logs")

    def __repr__(self):
        return f"<ProcLog {self.stage}:{self.status}>"


class ExtractionResult(Base):
    __tablename__ = "extraction_results"

    id                 = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id         = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), unique=True)
    raw_markdown       = Column(Text)
    raw_entities_json  = Column(JSONB)
    structured_json    = Column(JSONB)
    confidence_scores  = Column(JSONB)
    missing_fields     = Column(ARRAY(String))
    quality_score      = Column(Numeric(5, 2))
    created_at         = Column(DateTime, server_default=func.now())

    invoice = relationship("Invoice", back_populates="extraction")

    def __repr__(self):
        return f"<ExtractionResult invoice_id={self.invoice_id} quality={self.quality_score}>"
