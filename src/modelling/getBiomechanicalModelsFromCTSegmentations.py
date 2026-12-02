import os
import sys
from subprocess import call
import pandas as pd
import shutil
import argparse

ITKTOCGAL_DIR =  '/home/Model-Extraction/'

def get_biomechanical_model(image_path, mesh_path, args):
    print(f"Output image: {image_path}, {os.path.exists(image_path)}")
    print(f"Output mesh: {mesh_path}, {os.path.exists(mesh_path)}")
    print(f"Arguments: {args}")
    print(os.path.exists(ITKTOCGAL_DIR))
    print(f"ITKTOCGAL_DIR: {ITKTOCGAL_DIR}")
    print(os.path.exists(ITKTOCGAL_DIR + 'ItkToCGAL'))
    print(f"Full path to ItkToCGAL: {ITKTOCGAL_DIR + 'ItkToCGAL'}")

    side = args.breast_side if args.breast_side is not None else ('R' if image_path.endswith('R.nrrd') else 'L')

    if os.path.exists(image_path) and (not os.path.exists(mesh_path) or args.overwrite):
        text = [ITKTOCGAL_DIR + 'ItkToCGAL',
                image_path,
                mesh_path,
                    '--facet_size', str(args.facet_size),
                    '--cell_size', str(args.cell_size),
                    '--facet_distance', str(args.facet_distance),
                    '--cell_radius_edge_ratio', str(args.cell_radius_edge_ratio),
                    '--bc', 'CT',
                    '--bc_thickness', str(args.bc_thickness),
                    '--breast_side', side]
        
        call(text)
    

def main():
    # Parsing command line arguments
    args = argparse.ArgumentParser()
    args.add_argument('--info_file', type=str, required=True, help='Path to the info file')
    args.add_argument('--bct_basedir', type=str, required=True, help='Path to the initial bCT segmentation folder')
    args.add_argument('--facet_size', type=float, default=3,  help='Facet size for the mesh')
    args.add_argument('--cell_size', type=float, default=3,  help='Cell size for the mesh')
    args.add_argument('--facet_distance', type=float, default=2, help='Facet distance for the mesh')
    args.add_argument('--cell_radius_edge_ratio', type=float, default=2, help='Cell radius edge ratio for the mesh')
    args.add_argument('--bc_thickness', type=float, default=2, help='Boundary condition thickness for the mesh')
    args.add_argument('--breast_side', type=str, default=None, help='Breast SIDE for the model')
    args.add_argument('--overwrite', action='store_true', help='Overwrite existing files')
    
    args = args.parse_args()    

    # Assigning command line arguments to variables
    BCT_BASEDIR = args.bct_basedir

    # Reading the info file into a pandas DataFrame
    df = pd.read_csv(args.info_file)

    # 
    for index, row in df.iterrows():
        # Reading information
        sample = row['Sample']
        print(sample)

        # Looking for the corresponding image:
        imagename = os.path.join(BCT_BASEDIR, sample + '.nrrd')
        outputdir = os.path.join(BCT_BASEDIR, sample)
        if not os.path.exists(outputdir):
            os.mkdir(outputdir)

        # Defining the output file names for the image and mesh
        outputimagename = os.path.join(outputdir, sample + '.nrrd')
        outputmeshname = os.path.join(outputdir, sample + '.vtk')
        if os.path.exists(imagename) and not os.path.exists(outputimagename):
            shutil.copyfile(imagename, outputimagename )

        print(f"Output image: {outputimagename}, {os.path.exists(outputimagename)}")
        print(f"Output mesh: {outputmeshname}, {os.path.exists(outputmeshname)}")
        # Generating the biomechanical model from the image and mesh
        get_biomechanical_model(outputimagename, outputmeshname, args)

    
if __name__ == "__main__":
    main()

