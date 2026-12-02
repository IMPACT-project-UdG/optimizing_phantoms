import numpy as np
import pandas as pd

# Choose a random thickness, between minimum and maximum thickness for each bin given the breast volume value
summary_table = pd.read_csv('../temporal_data/summary_table.csv')
volume_bins = np.load('../temporal_data/volume_bins.npy')

def random_thickness(BreastVolume, use_gaussian =False, seed=None):
    bin_range = np.digitize(BreastVolume, volume_bins)-1
    min_thickness = summary_table.iloc[bin_range]['min']
    max_thickness = summary_table.iloc[bin_range]['max']
    
    if use_gaussian:
        mean_thickness = (min_thickness + max_thickness) / 2
        std_thickness = (max_thickness - min_thickness) / 6
        if seed is not None:
            np.random.seed(seed)
        return np.round(np.clip(np.random.normal(mean_thickness, std_thickness), min_thickness, max_thickness), 2)
    
    if seed is not None:
        np.random.seed(seed)
    return np.round(np.random.uniform(min_thickness, max_thickness),2)


## Compute PCA coefficients for breast shape prediction
coefficients = np.load('../temporal_data/coefficients.npy', allow_pickle=True).item()

def predict_pc1(thickness):
    return coefficients['pc1'][0] * thickness + coefficients['pc1'][1]

def predict_pc2(sqrt_area, thickness):
    return coefficients['pc2'][0] * sqrt_area + coefficients['pc2'][1] * thickness + coefficients['pc2'][2]

def predict_chest_to_nipple(sqrt_area):
    return coefficients['chest_to_nipple'][0] * sqrt_area + coefficients['chest_to_nipple'][1]

def predict_breast_width(area, chest_to_nipple):
    return coefficients['breast_width'][0] * (area / chest_to_nipple) + coefficients['breast_width'][1]

def predict_pc4(pc2, breast_width, chest_to_nipple):
    return coefficients['pc4'][0] * pc2 + coefficients['pc4'][1] * breast_width + coefficients['pc4'][2] * chest_to_nipple + coefficients['pc4'][3]

def predict_all(breast_volume, thickness):
    pc1 = predict_pc1(thickness)
    
    area =breast_volume/thickness
    sqrt_area = np.sqrt(area)
    
    pc2 = predict_pc2(sqrt_area, thickness)
    chest_to_nipple = predict_chest_to_nipple(sqrt_area)
    breast_width = predict_breast_width(area, chest_to_nipple)
    pc4 = predict_pc4(pc2, breast_width, chest_to_nipple)
    return {
        "pc1": pc1,
        "pc2": pc2,
        "chest_to_nipple": chest_to_nipple,
        "breast_width": breast_width,
        "pc4": pc4
    }