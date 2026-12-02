import os
import pandas as pd
import numpy as np
import random

import vtk
from vtkmodules.vtkIOLegacy import vtkPolyDataReader

from vtk import (
    vtkTransform,
    vtkTransformFilter
    )

from third_party.abreast.abreast import Abreast
information = ['Thickness','Chest-to-nipple','BreastWidth','BreastThickness',
            'BreastVolume', 'Chest.Surface','PC1','PC2','PC3','PC4','PC5','PC6','PC7','PC8',
            'PC9','PC10','PC11','PC12','PC13','PC14','PC15']

def reorienting_vtk_pdm(vtk_file_path, output_file_path):
    reader = vtkPolyDataReader()
    reader.SetFileName(vtk_file_path)
    reader.Update()
    polydata = reader.GetOutput()

    # Rotation - Orienting the pca model in the sam direction than the ct image
    rot = vtkTransform()
    rot.RotateX(90)

    t_rot = vtkTransformFilter()
    t_rot.SetInputData(polydata)
    t_rot.SetTransform(rot)
    t_rot.Update()

    # flip the mesh along the y-axis
    flip = vtkTransform()
    flip.Scale(1, -1, 1)

    t_flip = vtkTransformFilter()
    t_flip.SetInputData(t_rot.GetOutput())
    t_flip.SetTransform(flip)
    t_flip.Update()

    # Translation - Translate tthe oriening th mes
    bounding_box = t_flip.GetOutput().GetBounds()

    trans = vtkTransform()
    trans.Translate(-bounding_box[0], -bounding_box[2],  -(bounding_box[5]+bounding_box[4])/2)

    t_trans = vtkTransformFilter()
    t_trans.SetInputData(t_flip.GetOutput())
    t_trans.SetTransform(trans)
    t_trans.Update()

    bounding_box = t_trans.GetOutput().GetBounds()

    # Writing
    writer = vtk.vtkPolyDataWriter()
    writer.SetFileName(output_file_path)
    writer.SetInputData(t_trans.GetOutput())
    writer.Write()
    

def computeVolume(points):
    points = np.array(points)
    #print(np.min(points,0))
    slices = np.unique(points[:, 2])
    slc_thickness = np.mean(np.diff(slices))
    if not slices.shape[0] == 30:
        print('Exit failure')
        # return(0)

    vol = 0
    for slc in slices:
        temp = points[:, 2] == slc  ## columna 1 slices
        subpoints = points[temp, :]

        mn = np.min(subpoints, 0)
        mx = np.max(subpoints, 0)

        ## columna 0 = frontal, towards nipple
        avg_1 = (subpoints[:-1, 0] + subpoints[1:, 0]) / 2

        ## columna 2 = lateral. sternum to armpit
        indexes = np.argsort(subpoints[:, 1])
        diff_2 = np.diff(subpoints[:, 1])

        vol += (avg_1 * diff_2 * slc_thickness)
    return np.sum(vol)

def computeVTKvolume(vtk_file_path):
    reader = vtkPolyDataReader()
    reader.SetFileName(vtk_file_path)
    reader.Update()

    polydata = reader.GetOutput()
    # points = np.array([polydata.GetPoint(i) for i in range(polydata.GetNumberOfPoints())])
    points = np.array(reader.GetOutput().GetPoints().GetData())
    
    return computeVolume(points)

def computeSurface(points):
    points = np.array(points)
    # print(np.min(points,0))
    slices = np.unique(points[:, 2])
    slc_thickness = np.mean(np.diff(slices))
    if not slices.shape[0] == 30:
        print('Exit failure')
    surf = 0
    for slc in slices:
        temp = points[:, 2] == slc  ## columna 2 slices
        subpoints = points[temp, :]

        mn = np.min(subpoints, 0)
        mx = np.max(subpoints, 0)

        ## columna 0 = frontal, towards the nipple
        # avg_1 = (subpoints[:-1, 0] + subpoints[1:, 0]) / 2

        ## columna 1 = lateral. from sternum to armpit
        # indexes = np.argsort(subpoints[:, 1])
        # diff_2 = np.diff(subpoints[:, 1])
        diff_2 = subpoints[-1,1] - subpoints[1,1]

        # vol += (avg_1 * diff_2 * slc_thickness)
        surf += (diff_2*slc_thickness)
    return np.sum(surf)

def extract_information(output_file_path, n_samples=1000, seed=42):
    f=open(output_file_path,'w')
    f.write(','.join(information) + '\n')

    random.seed(seed)
    for i in range(n_samples):
        results = []
        thickness = np.random.randint(30,91) ## abreast allow thickness between 30 and 90 mm

        breast = Abreast()
        breast.generate(thickness=float(thickness))
        vertex = breast._get_vertices(cartesian=True)
        lmbd = breast._getLambda()

        vol = computeVolume(vertex.T)
        surf = computeSurface(vertex.T)
        bbox = np.max(vertex.T,0) - np.min(vertex.T,0)

        results.append(thickness)
        results.extend(bbox.tolist())
        results.extend([vol/1000, surf/100])
        results.extend(lmbd.tolist())

        f.write(','.join(map(str, results)) + '\n')
    f.close()

if __name__ == "__main__":
    extract_information("output.csv", n_samples=15000)