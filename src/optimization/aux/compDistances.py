#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Oct 22 16:44:09 2021

@author: eloy
"""
# !/usr/bin/env python
import numpy as np
import argparse

from vtkmodules.vtkIOGeometry import (
    vtkOBJReader
)
import vtk
from vtkmodules.vtkFiltersCore import (
    vtkImplicitPolyDataDistance
)

from vtk import (vtkDistancePolyDataFilter,
                 vtkHausdorffDistancePointSetFilter,
                 vtkOBBTree)

from vtkmodules.vtkCommonCore import (
    vtkPoints,
    vtkFloatArray,
    vtkIdList
)

from vtk import (
    vtkUnstructuredGridReader,
    vtkTransform,
    vtkTransformFilter
)

from vtkmodules.vtkFiltersGeometry import (
    vtkDataSetSurfaceFilter
)

from vtkmodules.vtkIOLegacy import (
    vtkPolyDataReader,
    vtkPolyDataWriter,
    vtkUnstructuredGridWriter
)


def get_program_parameters():
    description = 'Read a .stl file.'
    epilogue = ''''''
    parser = argparse.ArgumentParser(description=description, epilog=epilogue,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('filename', help='42400-IDGH.stl')
    args = parser.parse_args()
    return args.filename


def close_window(iren):
    render_window = iren.GetRenderWindow()
    render_window.Finalize()
    iren.TerminateApp()
    del render_window, iren


def computeDistances_v2(obj_filename, vtk_filename):
    print(obj_filename)
    print(vtk_filename)

    # Reading pca model
    reader = vtkPolyDataReader()
    reader.SetFileName(obj_filename)
    reader.Update()
    
    # Reading compressed breast CT model
    reader_mesh = vtkUnstructuredGridReader()
    reader_mesh.SetFileName(vtk_filename)
    reader_mesh.ReadAllScalarsOn()
    reader_mesh.Update()

    # Extracting surface from the compressed CT model
    surface_filter = vtkDataSetSurfaceFilter()
    surface_filter.SetInputConnection(reader_mesh.GetOutputPort())
    surface_filter.Update()
    # print(np.array(surface_filter.GetOutput().GetPointData().GetArray(0)))

    # Extracting boundary condition points
    bc = np.where(np.array(surface_filter.GetOutput().GetPointData().GetArray(0)))

    # Computing bounding boxes for alignment
    bb1 = np.array(surface_filter.GetOutput().GetBounds())  ## vtk mesh
    bb0 = np.array(reader.GetOutput().GetBounds())  ## obj file

    # a. Rigid alignment
    # getting points from the obj and vtk surfaces
    pt0 = np.array(reader.GetOutput().GetPoints().GetData())
    pt1 = np.array(surface_filter.GetOutput().GetPoints().GetData())

    # Nipple location
    boolTempZ0 = pt0[:, 0] == np.max(pt0[:, 0])
    boolTempZ1 = pt1[:, 0] == np.max(pt1[:, 0])

    # Getting the mean location of the nipple points
    tempZ0 = np.mean(pt0[boolTempZ0, 2])
    tempZ1 = np.mean(pt1[boolTempZ1, 2])

    # Compute the translation vector to align the compressed mesh with the PCA model based on bounding boxes and nipple location
    moving = [bb0[0] - bb1[1],  ## aligned to the chest wall
              (bb0[3] + bb0[2]) / 2 - (bb1[3] + bb1[2]) / 2, ## centered in the mid position
              tempZ0-tempZ1] ## Centered in the nipple
              # ((bb0[5] + bb0[4]) / 2) - ((bb1[5] + bb1[4]) / 2) ] ## centered in the middel
              # bb0[5] - bb1[5]]  ##

    # Compressed Mesh alignment (regarding pca)
    tr2 = vtkTransform()
    tr2.Translate(moving)

    tp2 = vtkTransformFilter()
    tp2.SetInputConnection(surface_filter.GetOutputPort())
    tp2.SetTransform(tr2)
    tp2.Update()

    # B. Computing distances
    # points from the original pca model
    points3 = reader.GetOutput()

    ### New eloy
    bb = tp2.GetOutput().GetBounds()
    pt3 = np.array(tp2.GetOutput().GetPoints().GetData())

    # Selecting compression paddle and breast support points
    #b1 = np.where(pt3[:, 0] < (bb[0] + .5))
    b2 = np.where(pt3[:, 1] < (bb[2] + .5)) 
    b3 = np.where(pt3[:, 1] > (bb[3] - .5))

    # Combine all points to be removed (compression paddle, breast support, boundary conditions (i.e., bc))
    temp_b = np.append(b2, b3)
    temp_b = np.append(temp_b, bc)
    temp_b = np.unique(temp_b)

    # Now remove points of compression paddle, breast support and boundary condions using point ids
    ptIds = vtk.vtkIdTypeArray()
    ptIds.SetNumberOfTuples(temp_b.size)
    for i in range(temp_b.size):
        ptIds.SetTuple1(i, temp_b[i])

    remove = vtk.vtkRemovePolyData()
    remove.AddInputData(tp2.GetOutput())
    remove.SetPointIds(ptIds)
    remove.Update()

    # points3 = remove.GetOutput()
    #### end eloy

    ## Point-wise distances (point-to-point??)
    implicitPolyDataDistance = vtkImplicitPolyDataDistance()
    # implicitPolyDataDistance.SetInput(surface_filter.GetOutput())
    # implicitPolyDataDistance.SetInput(tp2.GetOutput())
    implicitPolyDataDistance.SetInput(remove.GetOutput())

    # Add distances to each point
    signedDistances = vtkFloatArray()
    signedDistances.SetNumberOfComponents(1)
    signedDistances.SetName('SignedDistances')

    # Evaluate the signed distance function at all of the grid points
    # REMEMBER: points3 contains the original points from the PCA model
    for pointId in range(points3.GetNumberOfPoints()):
        p = points3.GetPoint(pointId)
        signedDistance = implicitPolyDataDistance.EvaluateFunction(p)
        signedDistances.InsertNextValue(signedDistance)
    distances = np.array(signedDistances)

    """
    ## Polydata distances (point-to-point??)
    distanceFilter1 = vtkDistancePolyDataFilter()
    distanceFilter1.SetInputConnection(1, remove.GetOutputPort())
    distanceFilter1.SetInputConnection(0, reader.GetOutputPort())
    distanceFilter1.SignedDistanceOn()
    #distanceFilter1.ComputeSecondDistanceOn()
    #distanceFilter1.ComputeDirectionOn()
    distanceFilter1.Update()

    dist1 = np.array( distanceFilter1.GetOutput().GetPointData().GetScalars() )
    dist2 = np.array(distanceFilter1.GetSecondDistanceOutput().GetPointData().GetScalars())

    print(dist1.shape)
    print(dist1)
    print(dist2)
    print(dist2.shape)
    distances = np.append(dist1,dist2)
    #distances = dist1
    #print(np.min(dist1-dist2))
    """

    """
    ## Hausdorff Distance
    distanceFilter1 = vtkHausdorffDistancePointSetFilter()
    distanceFilter1.SetInputConnection(0, remove.GetOutputPort())
    distanceFilter1.SetInputConnection(1, reader.GetOutputPort())
    distanceFilter1.Update()
    distances = np.array(distanceFilter1.GetRelativeDistance())
    """

    print(' ')
    print(points3.GetNumberOfPoints())
    print(distances)
    # print('Surface filter bounds: ')
    # print(surface_filter.GetOutput().GetBounds())
    print('Surface filter # points: ' + str(remove.GetOutput().GetNumberOfPoints()))
    print('PCA # points: ' + str(reader.GetOutput().GetNumberOfPoints()))
    # print('Surface filter # polygons: ' + str(surface_filter.GetOutput().GetNumberOfCells()))
    print('Distance shape: ' + str(distances.shape))
    print('Avg Distance: ' + str(np.mean(np.abs(distances))))

    dist = np.sum(np.abs(distances))
    print('Distance: ' + str(np.sum(np.abs(distances))))

    # C. Visualization (optional)
    # to visualise the aligned mesh, you can use a VTK renderer if needed
    # Compressed Mesh alignment (regarding pca)
    mov = [- bb1[0] - 1,  
                (bb0[3] + bb0[2]) / 2 - (bb1[3] + bb1[2]) / 2, ## centered in the mid position
                tempZ0-tempZ1] ## Centered in the nipple

    tr2 = vtkTransform()
    tr2.Translate(mov)

    tp2 = vtkTransformFilter()
    tp2.SetInputConnection(surface_filter.GetOutputPort())
    tp2.SetTransform(tr2)
    tp2.Update()
    
    # saving the aligned compressed mesh
    writer = vtkPolyDataWriter()
    writer.SetFileName(vtk_filename.replace(".vtk", "_aligned.vtk"))
    writer.SetInputConnection(tp2.GetOutputPort())
    writer.Write()

    return dist


if __name__ == "__main__":
    import sys

    #computeDistances_v2()