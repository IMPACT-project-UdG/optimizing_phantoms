import os
import re
from glob import glob as glob
import pandas as pd
import SimpleITK as sitk
import numpy as np


##  DICOM to NRRD Conversion
def natural_sort_key(string):
    """Key function for natural sorting"""
    return [int(s) if s.isdigit() else s for s in re.split(r'(\d+)', string)]

def convert_dicom_series_to_nrrd(dicom_folder, output_folder, voxel_spacing):
    print(f'Reading the dicom files of {dicom_folder}')
    # Read the DICOM series
    reader = sitk.ImageSeriesReader()
    dicom_series = reader.GetGDCMSeriesFileNames(dicom_folder)
    reader.SetFileNames(dicom_series)
    image = reader.Execute()
    
    # Set the voxel spacing
    image.SetSpacing(voxel_spacing)

    labelimfilter = sitk.LabelShapeStatisticsImageFilter()
    labelimfilter.Execute(image)

    box = labelimfilter.GetBoundingBox(3)
    print(box)

    image = image[box[0]:(box[0]+box[3]),
                    box[1]:(box[1]+box[4]),
                    box[2]:(box[2]+box[5])]

    # Save the NRRD file
    nrrd_file = os.path.join(output_folder, os.path.splitext(os.path.basename(dicom_folder))[0] + '.nrrd')
    print(f'Writing the nrrd {nrrd_file}')
    sitk.WriteImage(image, nrrd_file)

## 

def resample_to_isotropic(image_path, isotropic_spacing):
    """
    Resample the input image to isotropic spacing and relabel the image labels.

    NOTE: This function was used to convert the input images from UC Davis-CT scans 
    to isotropic Radboud format spacing and relabel the image labels. Check transformations applied for correctness.

    Args:
        image_path (str): Path to the input image file.
        isotropic_spacing (float): Desired isotropic voxel spacing.

    Returns:
        None
    """
    print('Input Image: ')
    print(image_path)

    # Read the input image using SimpleITK
    reader = sitk.ImageFileReader()
    reader.SetFileName(image_path)
    input_image = reader.Execute()

    # Define the new origin and direction for the image
    origin = [0.0, 0.0, 0.0] ## force to the origin at (0,0,0)
    spacing = input_image.GetSpacing()

    # Convert the SimpleITK image to a NumPy array for processing
    np_image = sitk.GetArrayFromImage(input_image)
    np_image = np.transpose(np_image, [2, 1, 0]) ## check 
    np_image = np.flipud(np_image) ## check 

    ## Relabeling the image labels
    temp_img = np_image.copy()
    temp_img[np_image == 3] = 1 
    temp_img[np_image == 1] = 2
    temp_img[np_image == 2] = 3
    np_image = temp_img

    ### New  sitk image
    new_image = sitk.GetImageFromArray(np_image)
    new_image.SetSpacing([spacing[2], spacing[1], spacing[0]])
    new_image.SetOrigin(origin)


    # mean_filter = sitk.MeanImageFilter()
    mean_filter = sitk.MedianImageFilter()
    mean_filter.SetRadius(3)
    new_image = mean_filter.Execute(new_image)

    # Define the desired isotropic spacing
    desired_spacing = (isotropic_spacing, isotropic_spacing, isotropic_spacing)

    # Get the original image's spacing and size
    original_spacing = new_image.GetSpacing()
    original_size = new_image.GetSize()

    # Calculate the new size of the resampled image
    new_size = [int(round(original_size[i] * (original_spacing[i] / desired_spacing[i]))) for i in range(3)]


    # Set up the resampling filter
    resample_filter = sitk.ResampleImageFilter()
    resample_filter.SetOutputSpacing(desired_spacing)
    resample_filter.SetSize(new_size)
    resample_filter.SetOutputOrigin(origin)
    resample_filter.SetOutputDirection(new_image.GetDirection())
    resample_filter.SetTransform(sitk.Transform())
    resample_filter.SetDefaultPixelValue(0)
    # resample_filter.SetInterpolator(sitk.sitkNearestNeighbor)
    resample_filter.SetInterpolator(sitk.sitkLinear)
    new_image = resample_filter.Execute(new_image)

    np_image = sitk.GetArrayFromImage(new_image)
    #np_image = np.transpose(np_image, [2, 1, 0])
    #np_image = np.flipud(np_image)
    np_image = np.ceil(np_image)
    np_image = np_image.astype(np.uint8)


    temp_img = np_image.copy()
    temp_img[np_image == 1] = 3
    temp_img[np_image == 2] = 1
    temp_img[np_image == 3] = 2
    np_image = temp_img

    ### New  sitk image
    new_image = sitk.GetImageFromArray(np_image)
    new_image.SetSpacing(desired_spacing)
    new_image.SetOrigin(origin)

    # Save the resampled image
    resampled_file = os.path.join(os.path.dirname(image_path), os.path.basename(image_path).replace('.nrrd','_resampled.nrrd'))
    print('')
    print(f'Writing the resampled nrrd {resampled_file}')

    writer = sitk.ImageFileWriter()
    writer.SetFileName(resampled_file)
    writer.Execute(new_image)


##  Breast Metrics
def compute_breast_width(image, background=0):
    array = sitk.GetArrayFromImage(image)
    mask = array != background
    width = image.GetSpacing()[1] * np.max(np.sum(mask, axis=(1)))
    return width / 10

def compute_breast_height(image, background=0):
    array = sitk.GetArrayFromImage(image)
    mask = array != background
    height = image.GetSpacing()[0] * np.max(np.sum(mask, axis=(0)))
    return height / 10

def compute_breast_volume(image, background=0):
    array = sitk.GetArrayFromImage(image)
    voxel_volume = np.prod(image.GetSpacing())
    breast_volume = np.sum(array != background) * voxel_volume
    return breast_volume /1000

def compute_glandular_volume(image, background=0, glandular_label=2):
    array = sitk.GetArrayFromImage(image)
    voxel_volume = np.prod(image.GetSpacing())
    glandular_volume = np.sum(array == glandular_label) * voxel_volume
    return glandular_volume / 1000

def compute_glandular_ratio(image, background=0, glandular_label=2):
    array = sitk.GetArrayFromImage(image)
    voxel_volume = np.prod(image.GetSpacing())
    glandular_volume = np.sum(array == glandular_label)/np.sum(array != background)
    return glandular_volume

def collecting_breast_metrics(image_path, background=0, glandular_label=2):
    image = sitk.ReadImage(image_path)
    width = compute_breast_width(image, background)
    height = compute_breast_height(image, background)
    volume = compute_breast_volume(image, background)
    glandular_volume = compute_glandular_volume(image, background, glandular_label)
    glandular_ratio = compute_glandular_ratio(sitk.ReadImage(image_path), background, glandular_label)
    return {
        "BreastWidth": np.round(width, 2),
        "BreastHeight": np.round(height, 2),
        "BreastVolume": np.round(volume, 3),
        "GlandularVolume": np.round(glandular_volume, 2),
        "GlandularRatio": np.round(glandular_ratio, 2)
    }