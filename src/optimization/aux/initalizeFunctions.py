import os
import sys
sys.path.append('/aux/')


import datetime
import aux
import pandas as pd
import numpy as np
import argparse

from scipy import optimize

from aux.optimizationFunctions import noop_min, MyTakeStep, MyBounds

from aux.toCompress import compressionFunction, reconstructMesh, posingMesh
from aux.compDistances import computeDistances_v2
from aux.auxiliarDefinitions import elasticParameters, computesGravity
from aux.writeNiftyModel import writeNiftyModel
np.bool = np.bool_

## Auxiliar definitions

def get_arguments():
    # Parsing command line arguments
    args = argparse.ArgumentParser()
    args.add_argument('--info_file', type=str, required=True, help='Path to the info file')
    args.add_argument('--bct_basedir', type=str, required=True, help='Path to the BCT base directory')
    args.add_argument('--niftysimEjecutablePath', type=str, default='../../../third_party/niftysim/build/source/niftysim', help='Path to the NiftySim executable')
    args.add_argument('--baseline',  action='store_true', help='Flag to indicate if baseline should be used')
    args.add_argument('--overwrite', action='store_true', help='Flag to indicate if existing files should be overwritten')

    args.add_argument('--model', type=str, default='ISOTROPIC', help='Path to the model file')
    args.add_argument('--CN_force', action='store_true', help='Force applied in the chest-to-nipple direction')
    args.add_argument('--use_rotation', action='store_true', help='Flag to indicate if rotation should be used')

    args.add_argument('--max_iters', type=int, default=100, help='Maximum number of iterations for the optimization')
    args.add_argument('--iter_success', type=int, default=20, help='Number of iterations for which the optimization must be successful before stopping')
    args = args.parse_args()   
    return args


def initialize_baseline():
    parameters = {
        'gravity': 9127, 
        'offset': 26.2,
        'E_fat': 4.45,
        'E_gland': 9.59 / 4.45,
        'E_skin': 174 / 4.45,
        'nu_poisson': 0.4995,
        'CN_force': 0.0682 * 1e5,
        'rot_CN': 0,
        'rot_Y': 0,
        'anisotropyRatio':1,
    }
    return parameters

def initialize_parameters(row, args):
    ## La compression es en el eje y, que es el vertical. Con lo cual hay que rotar un poco respecto a este
    ## El eje X representa la dirección chest-to-nipple ( revisar la eliminación de la gravedad)
    # rot_CN = 10
    # rot_Y = 10
    parameters = {
        'gravity': computesGravity(row['BreastVolume']), ## Volume in cc
        'offset': (row['BreastHeight'] - row['Thickness'])*0.5, ## 10*(heigth-thickness)/2
        'E_fat': elasticParameters[0][0],
        'E_gland': elasticParameters[1][0] / elasticParameters[0][0],
        'E_skin': elasticParameters[2][0] / elasticParameters[0][0],
        'nu_poisson': elasticParameters[0][1],
        'CN_force': computesGravity(row['BreastVolume']) if args.CN_force else 0,
        'rot_CN': 0,
        'rot_Y': 0,
        'anisotropyRatio': 1 if args.model == 'ISOTROPIC' else 0.5,

    }
    return parameters

def minim_bounds(parameters, args):
    bounds = {
        'gravity': 0.5 * parameters['gravity'],
        'offset': 0,
        'E_fat': 0.5 * parameters['E_fat'],
        'E_gland': 1, # ratio between E_gland and E_fat
        'E_skin': 10, # ratio between E_skin and E_fat
        'nu_poisson': 0.495,
        'CN_force': 0.001 * parameters['gravity'] if args.CN_force else 0,
        'rot_CN': -10 if args.use_rotation else 0,
        'rot_Y': -10 if args.use_rotation else 0,
        'anisotropyRatio': .25 if args.model!='ISOTROPIC' else 1,
        }
    return bounds

def maxim_bounds(parameters, args):
    bounds = {
        'gravity': 5 * parameters['gravity'],
        'offset': parameters['offset']*2,
        'E_fat': 20*parameters['E_fat'],
        'E_gland': 20, # ratio between E_gland and E_fat
        'E_skin': 60, # ratio between E_skin and E_fat
        'nu_poisson': 0.4999,
        'CN_force': 10*parameters['gravity'] if args.CN_force else 0,
        'rot_CN': 10 if args.use_rotation else 0,
        'rot_Y': 10 if args.use_rotation else 0,
        'anisotropyRatio': 2 if args.model!='ISOTROPIC' else 1,
    }
    return bounds

def total_bounds(parameters, args):
    minimus = minim_bounds(parameters, args)
    maximix = maxim_bounds(parameters, args)
    return list(zip(minimus.values(), maximix.values()))