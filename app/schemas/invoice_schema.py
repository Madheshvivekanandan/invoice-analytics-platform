from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date


class LineItemSchema(BaseModel):
    description: Optional[str] = None
    quantity:    Optional[float] = None
    unit:        Optional[str] = None
    unit_price:  Optional[float] = None
    net_worth:   Optional[float] = None
    vat_rate:    Optional[str] = None
    gross_worth: Optional[float] = None


class InvoiceMetaSchema(BaseModel):
    invoice_number: Optional[str] = None
    invoice_date:   Optional[str] = None
    due_date:       Optional[str] = None
    currency:       Optional[str] = "USD"
    payment_terms:  Optional[str] = None
    po_number:      Optional[str] = None


class SellerSchema(BaseModel):
    name:    Optional[str] = None
    address: Optional[str] = None
    tax_id:  Optional[str] = None
    iban:    Optional[str] = None


class ClientSchema(BaseModel):
    name:    Optional[str] = None
    address: Optional[str] = None
    tax_id:  Optional[str] = None


class SummarySchema(BaseModel):
    subtotal:          Optional[float] = None
    tax_amount:        Optional[float] = None
    total_gross_worth: Optional[float] = None


class InvoiceSchema(BaseModel):
    invoice_meta:      InvoiceMetaSchema = Field(default_factory=InvoiceMetaSchema)
    seller:            SellerSchema      = Field(default_factory=SellerSchema)
    client:            ClientSchema      = Field(default_factory=ClientSchema)
    line_items:        List[LineItemSchema] = Field(default_factory=list)
    summary:           SummarySchema     = Field(default_factory=SummarySchema)
    confidence_scores: dict              = Field(default_factory=dict)
    missing_fields:    List[str]         = Field(default_factory=list)
    quality_score:     float             = 0.0
