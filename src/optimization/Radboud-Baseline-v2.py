import os
import sys

sys.path.append('/aux/')
import datetime
import aux
import pandas as pd
import numpy as np
from scipy import optimize
from scipy.optimize import OptimizeResult

from aux.toCompress import compressionFunction, reconstructFuckingMesh, posingFuckingMesh
from aux.compDistances import computeDistances_v2
from aux.writeNiftyModel import writeNiftyModel
np.bool = np.bool_


### Working files & folders
info = '/home/Radboud/Radboud-predictedThicknes.csv'  ## Docker container

BCT_basedir = '/home/Radboud' ## Initial bCT segmentation folder
PCA_basedir = '/home/phantoms-PCA'

MATERIAL = 'ISOTROPIC'

## Auxiliar definitions
global meshname
#global pcafilname
global vtkfilename
global nifysimmodelname

global patient
global thickness

#global log_file
## end aux def



## Auxiliar functions

def optimizationFunction(variable):
    ## current time
    print(" ")
    now=datetime.datetime.now()
    print(now)

    ## definitions
    material = 'NH'
    anisotropyRatio = 0

    ## variables
    gravity = variable[0]
    offset = variable[1]
    g0 = variable[2]
    E_fat = variable[3]
    E_gland = variable[4]
    E_skin = variable[5]
    ## La compression es en el eje y, que es el vertical. Con lo cual hay que rotar un poco respecto a este
    ## El eje X representa la dirección chest-to-nipple ( revisar la eliminación de la gravedad)
    rot_CN = variable[6]
    rot_Y = variable[7]

    ## Write info
    newline = [str(item) for item in variable]

    ## compression function - Removing gravity
    output_mesh_v1 = 'temp_mesh_final_baseline.vtk'
    idx = compressionFunction(patient, thickness, meshname, output_mesh_v1, nifysimmodelname, g0, offset, material,
                              anisotropyRatio, E_fat, E_gland, E_skin, compression=False, gravity_direction=[-1,0,0])

    #idx = compressionFunction(patient, thickness, meshname, nifysimmodelname, gravity, offset, 'NH', anisotropyRatio)
    if idx==ValueError:
        #return ValueError
        return 999999999999

    ### reconstruct fucking mesh
    meshname_v2 = os.path.join(os.path.dirname(meshname), output_mesh_v1)
    reconstructFuckingMesh(meshname, meshname_v2)

    ## orienting the mesh
    #temp_mesh_name_0 = os.path.join(os.path.dirname(meshname), 'temp_tranforming.vtk')
    posingFuckingMesh(meshname_v2, meshname_v2, rot_CN, rot_Y)

    #grav_dir_0 = [-1, 0, 0]
    #grav_dir = []


    ## compression function - Compression
    output_mesh_v2 = patient + '-compressedMesh-final-baseline.vtk'
    idx2 = compressionFunction(patient, thickness, meshname_v2, output_mesh_v2, nifysimmodelname, gravity, offset, material,
                              anisotropyRatio, E_fat, E_gland, E_skin, compression=True)
    if idx2 == ValueError:
        # return ValueError
        return 999999999999

    ##
    output_mesh_v2 = os.path.join(os.path.dirname(meshname_v2), output_mesh_v2 )
    reconstructFuckingMesh(meshname_v2, output_mesh_v2)

    ## computing distances
    vtkfilename = os.path.join(patientdir, output_mesh_v2)
                               #patient + '-compressedMesh.vtk')

    """
    metric = computeDistances_v2(pcafilename, vtkfilename)
    metric = np.round(metric,4)

    ## write log_file
    newline.append(str(metric))
    newline.append(now.__str__())
    log_file.write(','.join(newline) + '\n')

    print(metric)
    print(" ")
    """
    return(0.0)


def computesGravity(volume):
    return 9.8*volume
## end aux funtions



## Beguining optimization
df = pd.read_csv(info)

for index, row in df.iterrows():
    ## Reading information
    patient = row['Patient']
    thickness = row['Thickness']
    height= row['BreastHeightMm']
    volume = row['BreastVolumeCm3']
    if thickness<30: thickness=30
    if thickness>90: thickness=90

    print(patient)
    print(thickness)
    print(' ')

    ### OLD
    patientdir = os.path.join(BCT_basedir, patient)
    meshname = os.path.join(patientdir, patient + '_Segmented.vtk')
    # pcafilename = os.path.join(PCA_basedir, patient+'.vtk')

    ### NEW
    # defining niftysim model name
    nifysimmodelname = os.path.join(patientdir, patient + '-baseline-final-niftysim.xml')
    ## reading vtk compressed mesh
    vtkfilename = os.path.join(patientdir, patient + '-baseline-final-compressedMesh.vtk')

    anisotropyRatio = 0.0

    if os.path.exists(meshname) and not(os.path.exists(nifysimmodelname)):
        ## Optimization
        # initial params:
        # gravity = 4905
        # gravity = computesGravity(volume)

        # offset = 50 ## mm
        print("height: " + str(height))
        print("thickness: "+ str(thickness))
        # offset = (height-thickness)/2

        ### CAMBIAR LOS NOMBRES DE LAS MALLAS TEMPORALES
        ###
        E_fat = 4.45
        E_gland = 9.59 / E_fat
        E_skin = 174 / E_fat
        nu_poisson = 0.4995
        ##Gustavo results
        gravity = 9127
        offset = 26.6
        ## CN Force - Gustavo
        gX = 0.0682 * 1000
        # gZ = 0.4261
        # Unknown from Gustavo
        rot_CN = 0
        rot_Y = 0

        print("offset: "+str(offset))



        ##  Optimization vector
        # Isotropic material model
        #x0 = [gravity, offset, g0]
        x0 = [gravity, offset, gX, E_fat, E_gland, E_skin, rot_CN, rot_Y]

        # anisotropic material model
        if not MATERIAL=='ISOTROPIC':
            x0 = [5*gravity, offset, gX, anisotropyRatio]


        # compression
        optimizationFunction(x0)
