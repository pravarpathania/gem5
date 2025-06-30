# import sys
# import numpy as np
# import pandas as pd
# from scipy import signal
# import matplotlib.pyplot as plt
# from scipy import stats
# from scipy.interpolate import CubicSpline
# import os
# import time

# #add hq
# # Determine directories relative to this script
# script_dir = os.path.dirname(os.path.abspath(__file__))
# root_dir = script_dir  # MFDFA_gem5 is the root for this module
# mfd_package_dir = os.path.join(root_dir, 'MFDFA')

# # Insert relative paths into sys.path for module resolution
# sys.path.insert(0, root_dir)
# sys.path.insert(1, mfd_package_dir)

# # Ensure the graphs directory exists
# graphs_dir = os.path.join(root_dir, 'graphs')
# os.makedirs(graphs_dir, exist_ok=True)

# # Import the MFDFA class from the local package
# from MFDFA import MFDFA

# # Constants
# mew_5000_15000 = 59750.6584644
# control_bool_5000_15000 = False

# # Buffer initialization
# buffer = [0] * 64

# def mfdfa(process_data, m, mew, router):
#     # Lag and q configuration
#     lag_data = np.unique(np.logspace(1.5, 3, 20).astype(int))
#     q_data = np.linspace(-5, 5, 21)
#     q_data = q_data[q_data != 0.0]  # Remove 0 to avoid division issues

#     # Run MFDFA
#     lag_data, fluct_data, fluct_q0_data, F_df_data = MFDFA(
#         np.array(process_data), lag=lag_data, q=q_data, order=1, mew=mew_5000_15000, control_bool=control_bool_5000_15000
#     )
#     F_df_data.to_csv(f"{graphs_dir}/Fluctuation_df.csv", sep=' ')

#     # Prepare fluctuation data for analysis
#     fluct_q0_data = pd.Series(fluct_q0_data)
#     df_fluct_data = pd.DataFrame(fluct_data)
#     df_fluct_data.insert(loc=int(len(df_fluct_data.columns) / 2), column='fluct_q0', value=fluct_q0_data)

#     # Initialize slope and tq data
#     slope_data = []
#     tq_data = []

#     # Calculate slopes and tq values
#     for i, j in zip(df_fluct_data.columns, q_data):
#         valid_indices = ~np.isnan(df_fluct_data[i])
#         clean_lag_data = lag_data[valid_indices]
#         clean_fluct_data = df_fluct_data[i].dropna().values

#         if len(clean_lag_data) >= 2 and len(clean_fluct_data) >= 2:
#             C = np.polyfit(np.log10(clean_lag_data), np.log10(clean_fluct_data), 1)
#             slope_data.append(C[0])
#             tq_data.append(C[0] * j - 1)
#         else:
#             print(f"Skipping column {i} due to insufficient data.")

#     # Save figure f1
#     f1 = plt.figure(1)
#     f1.savefig(f"{graphs_dir}/f1.pdf", format="pdf", bbox_inches="tight")
    
#     # Prepare data for graphing and analysis
#     df_data = pd.DataFrame({
#         'q': q_data,
#         'hq': slope_data,
#         'h_diff': np.gradient(slope_data, q_data),
#         'tq': tq_data,
#         'alpha': np.gradient(tq_data, q_data),
#     })
#     df_data['d_alpha'] = df_data['q'] * df_data['alpha'] - df_data['tq']
#     df_data['cq'] = -1 * df_data['q'] ** 2 * (np.gradient(df_data['alpha']) / np.gradient(q_data))

#     # Identify q values at extrema of alpha
#     df_data['diff_alpha'] = df_data['alpha'].diff()
#     df_data['diff_alpha_shifted'] = df_data['diff_alpha'].shift(-1)
#     df_data['mul'] = df_data['diff_alpha'] * df_data['diff_alpha_shifted']

#     for i in df_data.loc[df_data['mul'] <= 0.0, 'q']:
#         df_data.loc[df_data['q'] == i, 'cq'] = 0.0

#     # Save figure f3
#     f3 = plt.figure(router + 64 + 64)
#     plt.plot(df_data['q'], df_data['tq'], lw=2, color='blue', marker='o')
#     plt.legend()
#     f3.savefig(f"{graphs_dir}/f3_{router}.pdf", format="pdf", bbox_inches="tight")
#     return tq_data[-3] / q_data[-3] if len(tq_data) > 3 and len(q_data) > 3 else None

# def calculate_tick_differences(tick_values):
#     return [np.diff(ticks).tolist() for ticks in tick_values]

# def final_function(hist):
#     if len(hist) < 64:
#         print(f"Error: Expected 64 entries in hist, but got {len(hist)}.")
#         return [0] * 64  # or raise an error

#     # Compute differences for each CPU
#     difference_arrays = calculate_tick_differences(hist)

#     input_dict = {}
#     for i, differences in enumerate(difference_arrays):
#         if len(differences) == 0:
#             print(f"Skipping CPU {i} due to insufficient tick values.")
#             continue
#         input_dict[i] = differences

#     # For each CPU, compute the metric using mfdfa and store it in buffer.
#     for i in range(len(difference_arrays)):
#         if i not in input_dict or len(input_dict[i]) == 0:
#             print(f"Skipping CPU {i} for mfdfa due to missing data.")
#             continue
#         buffer[i] = mfdfa(input_dict[i], 1, mew_5000_15000, i)

#     print("Buffer values (before conversion):")
#     for i, val in enumerate(buffer):
#         print(i, ":", val)
    
#     # Convert the buffer to a NumPy array and replace any NaNs with 0
#     buffer_array = np.nan_to_num(np.array(buffer), nan=0.0)
    
#     # Calculate the sum of the buffer elements.
#     sum_of_elements = np.sum(buffer_array)
#     if sum_of_elements == 0:
#         print("Error: Sum of buffer elements is zero, cannot calculate ratios.")
#         return [0] * 64

#     # Multiply by 64 and compute the normalized ratios.
#     ratio_array = (buffer_array * 64) / sum_of_elements
#     print("Buffer ratios (before conversion to int):")
#     for i, ratio in enumerate(ratio_array):
#         print(i, ":", ratio)
    
#     # Convert the ratios to integers, rounding as needed and forcing negatives to 0.
#     int_buffer = []
#     for val in ratio_array:
#         int_val = int(round(val))
#         if int_val < 0:
#             int_val = 0
#         int_buffer.append(int_val)
    
#     print("Buffer values (after conversion to int):")
#     for i, val in enumerate(int_buffer):
#         print(i, ":", val)
    
#     # Return the integer buffer ratios so that C++ can cast them correctly.
#     return int_buffer


import sys
import numpy as np
import pandas as pd
from scipy import signal
import matplotlib.pyplot as plt
from scipy import stats
from scipy.interpolate import CubicSpline
import os
import time

# Determine directories relative to this script
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = script_dir  # MFDFA_gem5 is the root for this module
mfd_package_dir = os.path.join(root_dir, 'MFDFA')

# Insert relative paths into sys.path for module resolution
sys.path.insert(0, root_dir)
sys.path.insert(1, mfd_package_dir)

# Ensure the graphs directory and subdirectories exist
graphs_dir = os.path.join(root_dir, 'graphs')
tq_dir = os.path.join(graphs_dir, 'tq')
hq_dir = os.path.join(graphs_dir, 'hq')

os.makedirs(graphs_dir, exist_ok=True)
os.makedirs(tq_dir, exist_ok=True)
os.makedirs(hq_dir, exist_ok=True)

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

    ############## Graph 1 (log Fluctuation vs log Scale for different q values) #################
    f1 = plt.figure(1, figsize=(12, 8))
    plt.clf()  # Clear the figure
    
    # Calculate slopes and tq values and plot Figure 1
    for i, j in zip(df_fluct_data.columns, q_data):
        valid_indices = ~np.isnan(df_fluct_data[i])
        clean_lag_data = lag_data[valid_indices]
        clean_fluct_data = df_fluct_data[i].dropna().values
        
        if len(clean_lag_data) >= 2 and len(clean_fluct_data) >= 2:
            C = np.polyfit(np.log10(clean_lag_data), np.log10(clean_fluct_data), 1)
            
            # Plot for Figure 1
            plt.plot(np.log10(clean_lag_data), np.log10(clean_fluct_data), 
                    lw=2.5, label='q={}, h(q)={:.2f}'.format(j, round(C[0], 3)))
            
            slope_data.append(C[0])
            tq_data.append(C[0] * j - 1)
        else:
            print(f"Skipping column {i} due to insufficient data.")

    # Finalize Figure 1
    plt.ylabel('log (Fluctuation)', fontsize=12, weight='bold')
    plt.xlabel('log (Scale)', fontsize=12, weight='bold')
    plt.xticks(fontsize=12, weight='bold')
    plt.yticks(fontsize=12, weight='bold')
    plt.legend(loc='lower right', fontsize=8, prop=dict(weight='bold'))
    plt.tight_layout()
    f1.savefig(f"{graphs_dir}/f1.pdf", format="pdf", bbox_inches="tight")
    plt.close(f1)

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
    
    # Find q at hq max for annotation
    hq_max_index = df_data['hq'].idxmax()
    q_at_hq_max = df_data.loc[hq_max_index, 'q']
    
    for i in df_data.loc[df_data['mul'] <= 0.0, 'q']:
        df_data.loc[df_data['q'] == i, 'cq'] = 0.0

    ############## Graph 2 (h(q) vs q) #################
    f2 = plt.figure(router + 64, figsize=(10, 6))
    plt.clf()  # Clear the figure
    
    plt.plot(df_data['q'], df_data['hq'], color='blue', lw=2, label='Data Dynamics')
    plt.axvline(x=q_at_hq_max, ymin=0, color='blue', linestyle='dashed')
    
    label_data = "q={:.2f}".format(q_at_hq_max)
    plt.annotate(label_data, (q_at_hq_max, 0.2), textcoords="offset points", 
                xytext=(5, 0), color='blue', fontweight='bold')
    
    plt.ylabel('h(q)', fontsize=12, weight='bold')
    plt.xlabel('q', fontsize=12, weight='bold')
    plt.xticks(fontsize=12, weight='bold')
    plt.yticks(fontsize=12, weight='bold')
    plt.legend(fontsize=12, prop=dict(weight='bold'))
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    f2.savefig(f"{hq_dir}/hq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
    plt.close(f2)

    ############## Graph 3 (t(q) vs q) #################
    f3 = plt.figure(router + 64 + 64, figsize=(10, 6))
    plt.clf()  # Clear the figure
    
    plt.plot(df_data['q'], df_data['tq'], lw=2, color='blue', marker='o', markersize=4)
    
    # Optional: Add linear fit line (as in original code)
    if len(tq_data) > 3 and len(q_data) > 3:
        m1_data = (tq_data[3] - tq_data[0]) / (q_data[3] - q_data[0])
        c1_data = tq_data[3] - m1_data * q_data[3]
        x_data = np.linspace(q_data.min(), q_data.max(), 50)
        plt.plot(x_data, m1_data * x_data + c1_data, color='blue', 
                linestyle='dashed', lw=2, alpha=0.7, label='Linear Fit')
    
    plt.ylabel('τ(q)', fontsize=12, weight='bold')
    plt.xlabel('q', fontsize=12, weight='bold')
    plt.xticks(fontsize=12, weight='bold')
    plt.yticks(fontsize=12, weight='bold')
    plt.legend(fontsize=12, prop=dict(weight='bold'))
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    f3.savefig(f"{tq_dir}/tq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
    plt.close(f3)



    return tq_data[-3] / q_data[-3] if len(tq_data) > 3 and len(q_data) > 3 else None

def calculate_tick_differences(tick_values):
    return [np.diff(ticks).tolist() for ticks in tick_values]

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
