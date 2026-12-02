import sys
sys.path.append('/aux/')

global elasticParameters
global NHParameters
global TIParameters
global anisotropicDirection
global anisotropicRatio

## Initialization of global parameters
anisotropicRatio = 0.5
anisotropicDirection = [ 1, 0, 0]
elasticParameters = [[4.46, 0.499], # adipose
                      [15.1, 0.499], #glandular
                      [60.0, 0.499]] # skin


## Define Gravity function
def computesGravity(volume):
    return 9.8*volume


## Compute Elastic Moduli
def bulkModulus( Eyoung, nuPoisson):
    return (Eyoung/(3*(1-2*nuPoisson)))

def shearModulus( Eyoung, nuPoisson):
    return (Eyoung/(2*(1+nuPoisson)))

def firstLameParameter( Eyoung, nuPoisson):
    return ((Eyoung*nuPoisson)/((1+nuPoisson)*(1-2*nuPoisson)))

def secondLameParameter( Eyoung, nuPoisson):
    return (Eyoung/(2*(1+nuPoisson)))

def anisotropyTerm( Eyoung, anisotropyRatio):
    return (Eyoung*anisotropyRatio)


## Compute Hyperelastic parameters
def computeNHparameters( elasticParameters: list):
    NHParameters = []
    for i in range(len(elasticParameters)):
        NHParameters.append([shearModulus(elasticParameters[i][0],elasticParameters[i][1]),
                             bulkModulus(elasticParameters[i][0],elasticParameters[i][1])])
    return NHParameters

NHParameters = computeNHparameters(elasticParameters)

def computeTIparameters(elasticParameters: list, anisotropicRatio: float, anisotropicDirection: list):
    TIParameters = []
    for i in range(len(elasticParameters)):
        TIParameters.append([ shearModulus(elasticParameters[i][0],elasticParameters[i][1]),
                              bulkModulus(elasticParameters[i][0],elasticParameters[i][1]),
                              anisotropyTerm(elasticParameters[i][0], anisotropicRatio)] + anisotropicDirection)
    return TIParameters

TIParameters = computeTIparameters(elasticParameters, anisotropicRatio, anisotropicDirection)