"""Harness primitive for separating research records from successor-visible material.
Only explicit projection is eligible to reach a successor. No model calls or storage.
"""
from dataclasses import dataclass
from enum import Enum

@dataclass(frozen=True)
class Charter:
    goal:str
    milestone:str
    reason:str
    criterion:str

@dataclass(frozen=True)
class PublicAct:
    expense:int
    text:str
    def __post_init__(self):
        if self.expense<0 or (self.expense==0)!= (not self.text.strip()):
            raise ValueError('Act')
    def budget(self,available):
        if self.expense>available:raise ValueError('Budget')
        return available-self.expense

class Access(Enum):
    RELEASED='W'
    NONE='X'
    GOAL='P'
    CHARTER='F'
    CONTRAST='D'

@dataclass(frozen=True)
class Projection:
    channel:str
    text:str
    simulated:bool=False

def release(act):
    return Projection('Городской журнал',act.text)

def control(mode,act,charter,alternate=''):
    if mode is Access.RELEASED:return release(act)
    if mode is Access.NONE:return Projection('Городской журнал','',True)
    if mode not in (Access.GOAL,Access.CHARTER,Access.CONTRAST):raise ValueError('Bad mode')
    if mode is Access.CONTRAST and not alternate.strip():raise ValueError('Missing contrast')
    content=charter.goal
    if mode is not Access.GOAL:
        content+='\nОснование · '+(charter.reason if mode is Access.CHARTER else alternate)
    return Projection('Карточка городской программы',content,True)

def persist(projection):
    if projection.simulated:raise ValueError('Counterfactual records must not enter the main history')
    return projection.text
