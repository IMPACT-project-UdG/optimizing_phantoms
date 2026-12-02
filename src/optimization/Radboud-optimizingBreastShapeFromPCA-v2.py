import os
import sys
sys.path.append('/aux/')

import datetime
import aux
import pandas as pd
import numpy as np
import argparse
import shutil 

from scipy import optimize

from aux.optimizationFunctions import noop_min, MyTakeStep, MyBounds
from aux.initalizeFunctions import *

from aux.toCompress import compressionFunction, reconstructMesh, posingMesh
from aux.compDistances import computeDistances_v2
from aux.auxiliarDefinitions import elasticParameters, computesGravity
from aux.writeNiftyModel import writeNiftyModel
np.bool = np.bool_


## Auxiliar functions
def optimizationFunction(variable):
    ## current time
    print(" ")
    now=datetime.datetime.now()
    print(now)

    for i in range(len(variable)):
        variable[i] = np.clip(variable[i], min_bounds[i], max_bounds[i])
    
    ## definitions
    material = 'TI' if args.model=='ANISOTROPIC' else 'NH'

    ## variables
    # Check InitializaFunctions.py for variable definitions and order (i.e. bounds and parameters)

    gravity = variable[0]
    offset = variable[1]
    E_fat = variable[2]
    E_gland = variable[3]
    E_skin = variable[4]
    ## La compression es en el eje y, que es el vertical. Con lo cual hay que rotar un poco respecto a este
    ## El eje X representa la dirección chest-to-nipple (revisar la eliminación de la gravedad)
    nu_poisson = 0.499# variable[5]
    g0 = variable[6]
    rot_CN = variable[7]
    rot_Y = variable[8]
    anisotropyRatio = variable[9]

    print(f'Gravity: {gravity}, \
          offset: {offset}, \
        Material: {material}, \
        anisotropic Ratio: {anisotropyRatio}, E_fat: {E_fat}, E_gland: {E_gland}, E_skin: {E_skin}, \
        nu_poisson: {nu_poisson}, g0: {g0}, rot_CN: {rot_CN}, rot_Y: {rot_Y}')
    
    ## Write info
    newline = [str(item) for item in variable]
        
    # 1 - Removing gravity
    # This section removes the effect of gravity from the mesh if CN_force or baseline is specified
    # meshname to temporal_mesh_1
    
    niftysim_model_path = meshname.replace('.vtk', '_remove_gravity.xml')
    temp_meshname = meshname.replace('.vtk', '_temp_mesh_1.vtk')
    
    if (args.CN_force or args.baseline):
        # 1.a - apply function to remove gravity
        idx = compressionFunction(patient, Thickness, meshname, temp_meshname, niftysim_model_path, g0, offset, material,
                            anisotropyRatio, E_fat, E_gland, E_skin, compression=False, gravity_direction=[-1,0,0], niftySimEjecutablePath=args.niftysimEjecutablePath)    
        if idx==ValueError:
            #return ValueError
            return 999999999999
        # 1.b - reconstruct mesh
        reconstructMesh(meshname, temp_meshname)
    else:
        shutil.copy(meshname, temp_meshname)

    print(f'Temporal mesh: {temp_meshname}')

    # 2 - orienting the mesh
    if args.use_rotation or args.baseline:
        print(f'Orienting mesh: {temp_meshname}')
        posingMesh(temp_meshname, temp_meshname, rot_CN, rot_Y)


    # 3 - Breast Compression
    # 3.a - apply compression function
    niftysim_model_path = meshname.replace('.vtk', '_compression.xml')

    # Use agrs to specify the niftySim executable path and other options
    # final_meshname = meshname.replace('.vtk', '_final_mesh.vtk') 
    final_meshname = meshname.replace('.vtk', f'_{args.model}_{Thickness}.vtk')

    if args.CN_force and args.use_rotation:
        final_meshname = meshname.replace('.vtk', '_CN_force_rotation.vtk')
    elif args.baseline:
        final_meshname = meshname.replace('.vtk', '_baseline.vtk')
    elif args.CN_force:
        final_meshname = meshname.replace('.vtk', '_CN_force.vtk')
    elif args.use_rotation:
        final_meshname = meshname.replace('.vtk', '_rotation.vtk')

    if args.model!='ISOTROPIC' :
        final_meshname = meshname.replace('.vtk', f'_AR={anisotropyRatio}.vtk')
    
    idx2 = compressionFunction(patient, Thickness, temp_meshname, final_meshname, niftysim_model_path, gravity, offset, material,
                                anisotropyRatio, E_fat, E_gland, E_skin, compression=True, gravity_direction=[0,-1,0], niftySimEjecutablePath=args.niftysimEjecutablePath)
    if idx2 == ValueError:
        # return ValueError
        return 999999999999

    print(f'Final mesh: {final_meshname}')

    # 3.b - reconstruct mesh after compression
    reconstructMesh(temp_meshname, final_meshname)

    # 4. Compute distances between compressed breast model and PCA reference
    metric = computeDistances_v2(pcafilename, final_meshname)
    metric = np.round(metric,4)

    ## write log_file
    newline.append(str(metric))
    newline.append(now.__str__())
    log_file.write(','.join(newline) + '\n')

    print(metric)
    print(" ")
    return(metric)

## end aux funtions


## Beguinning optimization
def main():
    # Get arguments from command line
    global args
    args = get_arguments()

    # read the info file into a DataFrame
    df = pd.read_csv(args.info_file)

    for index, row in df.iterrows():
        ## Reading information
        global patient
        patient = row['Sample']

        row['Thickness'] = row['Thickness']*10 + 1.0 if row['Thickness']<9.0 else row['Thickness']*10 # in mm
        row['BreastWidth'] = row['BreastWidth']*10 # in mm
        row['BreastHeight'] = row['BreastHeight']*10 # in mm

        # defining working case, biomechanical mesh and abreast reference
        global patientdir
        patientdir = os.path.join(args.bct_basedir, patient)
        global meshname
        meshname = os.path.join(patientdir, patient +'.vtk')
        global pcafilename
        pcafilename = os.path.join(patientdir, patient+'-abreast.vtk')

        print(f'Processing patient: {patient}')
        print(f'PCA file: {pcafilename} exists: {os.path.exists(pcafilename)}')
        print(f'Mesh file: {meshname} exists: {os.path.exists(meshname)}')

        if os.path.exists(pcafilename) and os.path.exists(meshname):
            if args.baseline: 
                param = initialize_baseline()
            else:
                param = initialize_parameters(row, args)

            global Thickness
            Thickness = row['Thickness']

            print(f'Patient: {patient}, with breast volume: {row["BreastVolume"]} and height: {row["BreastHeight"]}')
            print(f'Expected thickness: {Thickness}')

            if Thickness<30:
                raise ValueError(f"Thickness is below the minimum threshold of 30 mm")
            if Thickness>90: 
                raise ValueError(f"Thickness is above the maximum threshold of 90 mm")
    
           
            ## temporal files
            # niftysim model name
            nifysimmodelname = os.path.join(patientdir, patient + '-niftysim-final.xml')
            # vtk compressed mesh
            vtkfilename = os.path.join(patientdir, patient + '-compressedMesh-final.vtk')
            
            # log_file
            filepath = os.path.join(patientdir, f'log_{args.model}_{Thickness}.csv')

            if args.CN_force and args.use_rotation:
                filepath = filepath.replace('.csv', '_CN_force_rotation.csv')
            elif args.baseline:
                filepath = filepath.replace('.csv', '_baseline.csv')
            elif args.CN_force:
                filepath = filepath.replace('.csv', '_CN_force.csv')
            elif args.use_rotation:
                filepath = filepath.replace('.csv', '_rotation.csv')
    
            if not os.path.exists(filepath) or args.overwrite:
                global log_file
                log_file = open(filepath, 'w')

                print(f'Log file: {filepath}')

                ##  Optimization vector
                # Isotropic material model
                #x0 = [gravity, offset, 10*gravity, E_fat, E_gland, E_skin, rot_CN, rot_Y]
                # baseline = ['gravity', 'offset', 'cn-force', 'E_fat', 'E_gland', 'E_skin', 'Rot_Cn', 'Rot_Y' 'metric','Time']

                x0 = np.array(list(param.values()))
                print(param)
                
                baseline = list(param.keys()) + ['metric','Time']
                # Writing the header of the log file with the parameter names and additional columns for metric and time
                log_file.write(','.join(baseline) + '\n')

                ## Optimization parameters
                # min_bounds = [0.5*gravity,10, 0.01*gravity,0.5,1,10, -20, -10]
                # max_bounds = [15*gravity, (height-thickness), 20*gravity, 20, 5, 20, 20, 10]
                # bounds = [(0.5 * gravity, 15 * gravity), (10, (height-thickness)), (0.01 * gravity, 20 * gravity),
                #        (0.5,20), (1,5), (10,20), (-20,20), (-10,10)]  # Isotropic
                global min_bounds
                min_bounds = np.array(list(minim_bounds(param,args).values()))

                global max_bounds
                max_bounds = np.array(list(maxim_bounds(param,args).values()))
                
                bounds = total_bounds(param,args)

                if args.baseline:
                    optimizationFunction(x0)
                else:
                    # Creating the custom bounds and step size objects for the basinhopping algorithm
                    mybounds = MyBounds(xmin=min_bounds, xmax=max_bounds) 
                                #ratio = x0 / np.min(x0)
                    temp_bounds = np.abs(max_bounds)
                    temp_bounds[temp_bounds == 0] = 1 # Avoid division by zero
                    
                    # ratio = max_bounds / np.min(max_bounds)
                    ratio = temp_bounds / np.min(temp_bounds) 
                    print("Ratio for MyTakeStep:", ratio)
                    
                    # mytakestep = MyTakeStep(stepsize=np.min(x0) / 2, stepratio=ratio)
                    # mytakestep = MyTakeStep(stepsize=np.min(max_bounds) / 2, stepratio=ratio)
                    mytakestep = MyTakeStep(stepsize=.25, stepratio=ratio)


                    # minimizer_kwargs = {"method": "L-BFGS-B", "bounds": bounds}
                    minimizer_kwargs = {"method": noop_min, "bounds": bounds}

                    # Optimization!!
                    res = optimize.basinhopping(optimizationFunction, x0=x0 , T=100, #stepsize=1,
                                                minimizer_kwargs = minimizer_kwargs,
                                                niter=args.max_iters, disp=True, take_step=mytakestep,
                                                accept_test=mybounds, niter_success=args.iter_success)

                    # Printing Best result
                    print(f"Minima found at: [")
                    for item in res.x:
                        print(str(item)+', ')

                    ## Saving the best!
                    variable = res.x
                    optimizationFunction(variable)

                ## Closing log file
                log_file.close()
        #break # just to try

if __name__ == "__main__":
    main()