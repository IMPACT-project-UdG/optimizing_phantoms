#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Oct 22 16:42:05 2021

@author: eloy
"""
import sys
sys.path.append('/aux/')

import os.path
from typing import Optional
from subprocess import call
from shutil import copyfile
import numpy as np

from vtk import (
    vtkUnstructuredGridReader,
    vtkUnstructuredGridWriter,
    vtkTransform,
    vtkTransformFilter
)
from vtk.numpy_interface.dataset_adapter import numpyTovtkDataArray

from aux.writeNiftyModel import writeNiftyModel


def compressionFunction(patient, thickness, mesh_path, output_mesh_name, niftymodel_path, gravity, offset, material,
                        anisotropyRatio, E_fat, E_gland, E_skin, compression=True, gravity_direction=[0,1,0], niftySimEjecutablePath='../../../third_party/niftysim/build/source/niftysim'):

    # 1.Write NiftySim Model
    writeNiftyModel(mesh_path, niftymodel_path, thickness, gravity, offset, material, anisotropyRatio,
                    E_fat, E_gland, E_skin, compression, gravity_direction)

    # 2 Run NiftySim simulation
    # print(f'Gravity: {gravity}, \
    #       offset: {offset}, \
    #    Material: {material}, \
    #     anisotropic Ratio: {anisotropyRatio}, E_fat: {E_fat}, E_gland: {E_gland}, E_skin: {E_skin}')
    print('Beggining NiftySim compression')

    text = [niftySimEjecutablePath,
        '-x', niftymodel_path,
        '-v', '-t', '-sport',
        '-export-mesh',
         output_mesh_name]

    value = call(text)
    if not value ==0:
        return ValueError

    print('Finishing compression')


def reconstructMesh(initial_mesh, final_mesh):
    ## Read initial mesh
    reader_initial_mesh = vtkUnstructuredGridReader()
    reader_initial_mesh.SetFileName(initial_mesh)
    reader_initial_mesh.Update()
    ini_mesh = reader_initial_mesh.GetOutput()


    ## Read final mesh
    reader_final_mesh = vtkUnstructuredGridReader()
    reader_final_mesh.SetFileName(final_mesh)
    reader_final_mesh.Update()
    
    fnl_mesh = reader_final_mesh.GetOutput()
    fnl_points = np.array(fnl_mesh.GetPoints().GetData()) + np.array(fnl_mesh.GetPointData().GetArray('displacements'))

    ## Changing points
    ini_mesh.GetPoints().SetData(numpyTovtkDataArray(fnl_points,'Points'))

    ## Writing new mesh
    writer = vtkUnstructuredGridWriter()
    writer.SetFileName(final_mesh)
    writer.SetInputData(ini_mesh)
    writer.Update()
    #writer.Write()


def posingMesh(initial_mesh, final_mesh, rot_cn, rot_y):
    ## Read initial mesh
    reader_initial_mesh = vtkUnstructuredGridReader()
    reader_initial_mesh.SetFileName(initial_mesh)
    reader_initial_mesh.Update()
    ini_mesh = reader_initial_mesh.GetOutput()


    ## transforming the mesh
    bb = reader_initial_mesh.GetOutput().GetBounds()
    tr = vtkTransform()
    tr.Translate(-bb[0], -(bb[2]+bb[3])/2, -(bb[4]+bb[5])/2)
    tr.Update()

    tp_0 = vtkTransformFilter()
    tp_0.SetInputConnection(reader_initial_mesh.GetOutputPort())
    tp_0.SetTransform(tr)
    tp_0.Update()

    rot = vtkTransform()
    rot.RotateY(rot_y)
    rot.RotateX(rot_cn)
    rot.Update()

    tp_1 = vtkTransformFilter()
    tp_1.SetTransform(rot)
    tp_1.SetInputData(tp_0.GetOutput())
    tp_1.Update()

    ## Writing new mesh
    writer = vtkUnstructuredGridWriter()
    writer.SetFileName(final_mesh)
    writer.SetInputData(tp_1.GetOutput())
    writer.Update()
    #writer.Write()

if __name__ == "__main__":
    import sys
    #compressionFunction()
    #reconstructMesh()
    #posingMesh()