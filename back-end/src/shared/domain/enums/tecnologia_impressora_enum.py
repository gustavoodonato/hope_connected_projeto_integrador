from enum import Enum

class TecnologiaImpressoraEnum(str, Enum):
    FDM = "FDM"
    SLA = "SLA"
    DLP = "DLP"
    SLS = "SLS"
    DLMS = "DLMS"
    POLYJET = "Polyjet"
    EBM = "EBM"
    SLM = "SLM"
    MJF = "MJF"