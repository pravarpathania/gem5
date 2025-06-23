import sys
import numpy as np
import pandas as pd
from scipy import signal
import matplotlib.pyplot as plt
from scipy import stats
from scipy.interpolate import CubicSpline
# from MFDFA import MFDFA  # Assuming the MFDFA package is installed correctly
import os
import time

# Paths for custom modules and data
# sys.path.insert(0, '/home/pravar/MFDFA_gem5')
# sys.path.insert(1, '/home/pravar/MFDFA_gem5/MFDFA')

# # Ensure the graphs directory exists
# graphs_dir = '/home/pravar/MFDFA_gem5/graphs'
# os.makedirs(graphs_dir, exist_ok=True)


# Determine directories relative to this script
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = script_dir  # MFDFA_gem5 is the root for this module
mfd_package_dir = os.path.join(root_dir, 'MFDFA')

# Insert relative paths into sys.path for module resolution
sys.path.insert(0, root_dir)
sys.path.insert(1, mfd_package_dir)

# Ensure the graphs directory exists
graphs_dir = os.path.join(root_dir, 'graphs')
os.makedirs(graphs_dir, exist_ok=True)

# Import the MFDFA class from the local package
from MFDFA import MFDFA

# Constants
mew_5000_15000 = 59750.6584644
control_bool_5000_15000 = False

# Buffer initialization
buffer = [0] * 64

def mfdfa(process_data, m, mew, router):
    # Lag and q configuration
    lag_data = np.unique(np.logspace(1.5, 3, 20).astype(int))
    q_data = np.linspace(-5, 5, 21)
    q_data = q_data[q_data != 0.0]  # Remove 0 to avoid division issues

    # Run MFDFA
    lag_data, fluct_data, fluct_q0_data, F_df_data = MFDFA(
        np.array(process_data), lag=lag_data, q=q_data, order=1, mew=mew_5000_15000, control_bool=control_bool_5000_15000
    )
    F_df_data.to_csv(f"{graphs_dir}/Fluctuation_df.csv", sep=' ')

    # Prepare fluctuation data for analysis
    fluct_q0_data = pd.Series(fluct_q0_data)
    df_fluct_data = pd.DataFrame(fluct_data)
    df_fluct_data.insert(loc=int(len(df_fluct_data.columns) / 2), column='fluct_q0', value=fluct_q0_data)

    # Initialize slope and tq data
    slope_data = []
    tq_data = []

    # Calculate slopes and tq values
    for i, j in zip(df_fluct_data.columns, q_data):
        valid_indices = ~np.isnan(df_fluct_data[i])
        clean_lag_data = lag_data[valid_indices]
        clean_fluct_data = df_fluct_data[i].dropna().values

        if len(clean_lag_data) >= 2 and len(clean_fluct_data) >= 2:
            C = np.polyfit(np.log10(clean_lag_data), np.log10(clean_fluct_data), 1)
            slope_data.append(C[0])
            tq_data.append(C[0] * j - 1)
        else:
            print(f"Skipping column {i} due to insufficient data.")

    # Save figure f1
    f1 = plt.figure(1)
    f1.savefig(f"{graphs_dir}/f1.pdf", format="pdf", bbox_inches="tight")
    
    # Prepare data for graphing and analysis
    df_data = pd.DataFrame({
        'q': q_data,
        'hq': slope_data,
        'h_diff': np.gradient(slope_data, q_data),
        'tq': tq_data,
        'alpha': np.gradient(tq_data, q_data),
    })
    df_data['d_alpha'] = df_data['q'] * df_data['alpha'] - df_data['tq']
    df_data['cq'] = -1 * df_data['q'] ** 2 * (np.gradient(df_data['alpha']) / np.gradient(q_data))

    # Identify q values at extrema of alpha
    df_data['diff_alpha'] = df_data['alpha'].diff()
    df_data['diff_alpha_shifted'] = df_data['diff_alpha'].shift(-1)
    df_data['mul'] = df_data['diff_alpha'] * df_data['diff_alpha_shifted']

    for i in df_data.loc[df_data['mul'] <= 0.0, 'q']:
        df_data.loc[df_data['q'] == i, 'cq'] = 0.0

    # Save figure f3
    f3 = plt.figure(router + 64 + 64)
    plt.plot(df_data['q'], df_data['tq'], lw=2, color='blue', marker='o')
    plt.legend()
    f3.savefig(f"{graphs_dir}/f3_{router}.pdf", format="pdf", bbox_inches="tight")
    return tq_data[-3] / q_data[-3] if len(tq_data) > 3 and len(q_data) > 3 else None

def calculate_tick_differences(tick_values):
    return [np.diff(ticks).tolist() for ticks in tick_values]

# def final_function(hist):
#     if len(hist) < 64:
#         print(f"Error: Expected 64 entries in hist, but got {len(hist)}.")
#         return

#     difference_arrays = calculate_tick_differences(hist)

#     input_dict = {}
#     for i, differences in enumerate(difference_arrays):
#         if len(differences) == 0:
#             print(f"Skipping CPU {i} due to insufficient tick values.")
#             continue
#         input_dict[i] = differences

#     for i in range(len(difference_arrays)):
#         if i not in input_dict or len(input_dict[i]) == 0:
#             print(f"Skipping CPU {i} for mfdfa due to missing data.")
#             continue
#         buffer[i] = mfdfa(input_dict[i], 1, mew_5000_15000, i)

#     print("Buffer values:")
#     sum_of_elements = np.sum(buffer)
#     if sum_of_elements == 0:
#         print("Error: Sum of buffer elements is zero, cannot calculate ratios.")
#         return

#     buffer_multiplied = np.array(buffer) * 64
#     ratio_array = buffer_multiplied / sum_of_elements
#     for i, ratio in enumerate(ratio_array):
#         print(i, ":", ratio)

# def final_function(hist):
#     if len(hist) < 64:
#         print(f"Error: Expected 64 entries in hist, but got {len(hist)}.")
#         return [0] * 64  # or raise an error

#     difference_arrays = calculate_tick_differences(hist)

#     input_dict = {}
#     for i, differences in enumerate(difference_arrays):
#         if len(differences) == 0:
#             print(f"Skipping CPU {i} due to insufficient tick values.")
#             continue
#         input_dict[i] = differences

#     for i in range(len(difference_arrays)):
#         if i not in input_dict or len(input_dict[i]) == 0:
#             print(f"Skipping CPU {i} for mfdfa due to missing data.")
#             continue
#         buffer[i] = mfdfa(input_dict[i], 1, mew_5000_15000, i)

#     print("Buffer values (before conversion):")
#     for i, val in enumerate(buffer):
#         print(i, ":", val)
    
#     # Calculate the sum of all buffer values.
#     sum_of_elements = np.sum(buffer)
#     if sum_of_elements == 0:
#         print("Error: Sum of buffer elements is zero, cannot calculate ratios.")
#         return [0] * 64

#     # Multiply the buffer by 64 and compute ratios.
#     ratio_array = (np.array(buffer) * 64) / sum_of_elements

#     print("Buffer ratios (before conversion to int):")
#     for i, ratio in enumerate(ratio_array):
#         print(i, ":", ratio)
    
#     # Convert ratios to integers and force negative values to 0.
#     int_buffer = []
#     for val in ratio_array:
#         int_val = int(round(val))
#         if int_val < 0:
#             int_val = 0
#         int_buffer.append(int_val)
    
#     print("Buffer values (after conversion to int):")
#     for i, val in enumerate(int_buffer):
#         print(i, ":", val)
    
#     # Return the integer buffer ratios
#     return int_buffer
def final_function(hist):
    if len(hist) < 64:
        print(f"Error: Expected 64 entries in hist, but got {len(hist)}.")
        return [0] * 64  # or raise an error

    # Compute differences for each CPU
    difference_arrays = calculate_tick_differences(hist)

    input_dict = {}
    for i, differences in enumerate(difference_arrays):
        if len(differences) == 0:
            print(f"Skipping CPU {i} due to insufficient tick values.")
            continue
        input_dict[i] = differences

    # For each CPU, compute the metric using mfdfa and store it in buffer.
    for i in range(len(difference_arrays)):
        if i not in input_dict or len(input_dict[i]) == 0:
            print(f"Skipping CPU {i} for mfdfa due to missing data.")
            continue
        buffer[i] = mfdfa(input_dict[i], 1, mew_5000_15000, i)

    print("Buffer values (before conversion):")
    for i, val in enumerate(buffer):
        print(i, ":", val)
    
    # Convert the buffer to a NumPy array and replace any NaNs with 0
    buffer_array = np.nan_to_num(np.array(buffer), nan=0.0)
    
    # Calculate the sum of the buffer elements.
    sum_of_elements = np.sum(buffer_array)
    if sum_of_elements == 0:
        print("Error: Sum of buffer elements is zero, cannot calculate ratios.")
        return [0] * 64

    # Multiply by 64 and compute the normalized ratios.
    ratio_array = (buffer_array * 64) / sum_of_elements
    print("Buffer ratios (before conversion to int):")
    for i, ratio in enumerate(ratio_array):
        print(i, ":", ratio)
    
    # Convert the ratios to integers, rounding as needed and forcing negatives to 0.
    int_buffer = []
    for val in ratio_array:
        int_val = int(round(val))
        if int_val < 0:
            int_val = 0
        int_buffer.append(int_val)
    
    print("Buffer values (after conversion to int):")
    for i, val in enumerate(int_buffer):
        print(i, ":", val)
    
    # Return the integer buffer ratios so that C++ can cast them correctly.
    return int_buffer
