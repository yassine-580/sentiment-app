"""Contrat des requêtes HTTP."""
from typing import Literal
from pydantic import BaseModel, Field, field_validator

class AvisEntree(BaseModel):
    text:str=Field(min_length=1,max_length=2000)
    @field_validator('text')
    @classmethod
    def texte_non_blanc(cls,v:str)->str:
        if not v.strip():
            raise ValueError('Le texte ne peut pas être vide ou constitué de blancs')
        return v

class AvisSortie(BaseModel):
    label:Literal['POSITIVE','NEGATIVE','INDETERMINE']
    score:float=Field(ge=0,le=1)
    text:str
