"""Experimental arbitrary bijection, NOT a reading of the source wheel."""
from itertools import product, permutations
from .core import bits

# Standard-code amino-acid facts; NCBI translation table 1.
RNA_BASES="UCAG"
AA="FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
STANDARD=dict(zip(("".join(c) for c in product(RNA_BASES,repeat=3)),AA,strict=True))
DEFAULT={"00":"A","01":"C","10":"G","11":"U"}

def mapping(pattern, encoding=None):
    encoding=DEFAULT if encoding is None else encoding
    if set(encoding)!={"00","01","10","11"} or set(encoding.values())!=set("ACGU"):
        raise ValueError("base encoding must be a bijection")
    s=bits(pattern)
    return "".join(encoding[s[i:i+2]] for i in (0,2,4))

def inverse(codon,encoding=None):
    encoding=DEFAULT if encoding is None else encoding
    inv={v:k for k,v in encoding.items()}
    if len(codon)!=3 or any(c not in inv for c in codon): raise ValueError("invalid RNA codon")
    return "".join(inv[c] for c in codon)

def experiment(patterns):
    mappings=[]
    for bases in permutations("ACGU"):
        enc=dict(zip(("00","01","10","11"),bases))
        codons={mapping(p,enc) for p in patterns}
        mappings.append({"encoding":enc,"unique_codons":len(codons),"stop_patterns":sorted(p for p in patterns if STANDARD[mapping(p,enc)]=="*")})
    return mappings
