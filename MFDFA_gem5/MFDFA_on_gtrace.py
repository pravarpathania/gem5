# import sys
# import numpy as np
# import pandas as pd
# from scipy import signal
# import matplotlib.pyplot as plt
# from scipy import stats
# from scipy.interpolate import CubicSpline
# import os
# import time

# # Determine directories relative to this script
# script_dir = os.path.dirname(os.path.abspath(__file__))
# root_dir = script_dir  # MFDFA_gem5 is the root for this module
# mfd_package_dir = os.path.join(root_dir, 'MFDFA')

# # Insert relative paths into sys.path for module resolution
# sys.path.insert(0, root_dir)
# sys.path.insert(1, mfd_package_dir)

# # Ensure the graphs directory and subdirectories exist
# graphs_dir = os.path.join(root_dir, 'graphs')
# tq_dir = os.path.join(graphs_dir, 'tq')
# hq_dir = os.path.join(graphs_dir, 'hq')

# os.makedirs(graphs_dir, exist_ok=True)
# os.makedirs(tq_dir, exist_ok=True)
# os.makedirs(hq_dir, exist_ok=True)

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

#     ############## Graph 1 (log Fluctuation vs log Scale for different q values) #################
#     f1 = plt.figure(1, figsize=(12, 8))
#     plt.clf()  # Clear the figure
    
#     # Calculate slopes and tq values and plot Figure 1
#     for i, j in zip(df_fluct_data.columns, q_data):
#         valid_indices = ~np.isnan(df_fluct_data[i])
#         clean_lag_data = lag_data[valid_indices]
#         clean_fluct_data = df_fluct_data[i].dropna().values
        
#         if len(clean_lag_data) >= 2 and len(clean_fluct_data) >= 2:
#             C = np.polyfit(np.log10(clean_lag_data), np.log10(clean_fluct_data), 1)
            
#             # Plot for Figure 1
#             plt.plot(np.log10(clean_lag_data), np.log10(clean_fluct_data), 
#                     lw=2.5, label='q={}, h(q)={:.2f}'.format(j, round(C[0], 3)))
            
#             slope_data.append(C[0])
#             tq_data.append(C[0] * j - 1)
#         else:
#             print(f"Skipping column {i} due to insufficient data.")

#     # Finalize Figure 1
#     plt.ylabel('log (Fluctuation)', fontsize=12, weight='bold')
#     plt.xlabel('log (Scale)', fontsize=12, weight='bold')
#     plt.xticks(fontsize=12, weight='bold')
#     plt.yticks(fontsize=12, weight='bold')
#     plt.legend(loc='lower right', fontsize=8, prop=dict(weight='bold'))
#     plt.tight_layout()
#     f1.savefig(f"{graphs_dir}/f1.pdf", format="pdf", bbox_inches="tight")
#     plt.close(f1)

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
    
#     # Find q at hq max for annotation
#     hq_max_index = df_data['hq'].idxmax()
#     q_at_hq_max = df_data.loc[hq_max_index, 'q']
    
#     for i in df_data.loc[df_data['mul'] <= 0.0, 'q']:
#         df_data.loc[df_data['q'] == i, 'cq'] = 0.0

#     ############## Graph 2 (h(q) vs q) #################
#     f2 = plt.figure(router + 64, figsize=(10, 6))
#     plt.clf()  # Clear the figure
    
#     plt.plot(df_data['q'], df_data['hq'], color='blue', lw=2, label='Data Dynamics')
#     plt.axvline(x=q_at_hq_max, ymin=0, color='blue', linestyle='dashed')
    
#     label_data = "q={:.2f}".format(q_at_hq_max)
#     plt.annotate(label_data, (q_at_hq_max, 0.2), textcoords="offset points", 
#                 xytext=(5, 0), color='blue', fontweight='bold')
    
#     plt.ylabel('h(q)', fontsize=12, weight='bold')
#     plt.xlabel('q', fontsize=12, weight='bold')
#     plt.xticks(fontsize=12, weight='bold')
#     plt.yticks(fontsize=12, weight='bold')
#     plt.legend(fontsize=12, prop=dict(weight='bold'))
#     plt.grid(True, alpha=0.3)
#     plt.tight_layout()
    
#     f2.savefig(f"{hq_dir}/hq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
#     plt.close(f2)

#     ############## Graph 3 (t(q) vs q) #################
#     f3 = plt.figure(router + 64 + 64, figsize=(10, 6))
#     plt.clf()  # Clear the figure
    
#     plt.plot(df_data['q'], df_data['tq'], lw=2, color='blue', marker='o', markersize=4)
    
#     # Optional: Add linear fit line (as in original code)
#     if len(tq_data) > 3 and len(q_data) > 3:
#         m1_data = (tq_data[3] - tq_data[0]) / (q_data[3] - q_data[0])
#         c1_data = tq_data[3] - m1_data * q_data[3]
#         x_data = np.linspace(q_data.min(), q_data.max(), 50)
#         plt.plot(x_data, m1_data * x_data + c1_data, color='blue', 
#                 linestyle='dashed', lw=2, alpha=0.7, label='Linear Fit')
    
#     plt.ylabel('τ(q)', fontsize=12, weight='bold')
#     plt.xlabel('q', fontsize=12, weight='bold')
#     plt.xticks(fontsize=12, weight='bold')
#     plt.yticks(fontsize=12, weight='bold')
#     plt.legend(fontsize=12, prop=dict(weight='bold'))
#     plt.grid(True, alpha=0.3)
#     plt.tight_layout()
    
#     f3.savefig(f"{tq_dir}/tq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
#     plt.close(f3)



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
import warnings

# Suppress specific warnings to clean up output
warnings.filterwarnings("ignore", category=RuntimeWarning, message="invalid value encountered in divide")
warnings.filterwarnings("ignore", category=RuntimeWarning, message="Mean of empty slice")
warnings.filterwarnings("ignore", category=FutureWarning, message="The behavior of DataFrame.idxmax")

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

# Minimum data requirements
MIN_DATA_POINTS = 50  # Minimum number of data points required for MFDFA
DEFAULT_METRIC_VALUE = 0.5  # Default value when MFDFA cannot be computed

def validate_data(process_data):
    """Validate that data is suitable for MFDFA analysis."""
    if len(process_data) < MIN_DATA_POINTS:
        return False, f"Insufficient data points: {len(process_data)} < {MIN_DATA_POINTS}"
    
    if np.all(np.array(process_data) == process_data[0]):
        return False, "All data points are identical"
    
    if np.any(np.isnan(process_data)) or np.any(np.isinf(process_data)):
        return False, "Data contains NaN or infinite values"
    
    return True, "Data is valid"

def mfdfa(process_data, m, mew, router):
    """Perform MFDFA analysis with robust error handling."""
    
    # Validate input data
    is_valid, validation_msg = validate_data(process_data)
    if not is_valid:
        print(f"CPU {router}: Skipping MFDFA - {validation_msg}")
        return DEFAULT_METRIC_VALUE
    
    try:
        # Lag and q configuration
        lag_data = np.unique(np.logspace(1.5, 3, 20).astype(int))
        # Ensure lag values don't exceed half the data length
        max_lag = len(process_data) // 4
        lag_data = lag_data[lag_data <= max_lag]
        
        if len(lag_data) < 5:
            print(f"CPU {router}: Insufficient lag range for analysis")
            return DEFAULT_METRIC_VALUE
        
        q_data = np.linspace(-5, 5, 21)
        q_data = q_data[q_data != 0.0]  # Remove 0 to avoid division issues

        # Run MFDFA with error handling
        try:
            lag_data, fluct_data, fluct_q0_data, F_df_data = MFDFA(
                np.array(process_data), lag=lag_data, q=q_data, order=1, 
                mew=mew_5000_15000, control_bool=control_bool_5000_15000
            )
        except Exception as e:
            print(f"CPU {router}: MFDFA computation failed: {str(e)}")
            return DEFAULT_METRIC_VALUE

        # Check if MFDFA returned valid results
        if fluct_data is None or len(fluct_data) == 0:
            print(f"CPU {router}: MFDFA returned empty results")
            return DEFAULT_METRIC_VALUE

        # Save fluctuation data
        try:
            F_df_data.to_csv(f"{graphs_dir}/Fluctuation_df_{router}.csv", sep=' ')
        except Exception as e:
            print(f"CPU {router}: Failed to save fluctuation data: {str(e)}")

        # Prepare fluctuation data for analysis
        fluct_q0_data = pd.Series(fluct_q0_data)
        df_fluct_data = pd.DataFrame(fluct_data)
        
        if df_fluct_data.empty:
            print(f"CPU {router}: Empty fluctuation dataframe")
            return DEFAULT_METRIC_VALUE
            
        df_fluct_data.insert(loc=int(len(df_fluct_data.columns) / 2), column='fluct_q0', value=fluct_q0_data)

        # Initialize slope and tq data
        slope_data = []
        tq_data = []

        # Calculate slopes and tq values with validation
        valid_calculations = 0
        for i, j in zip(df_fluct_data.columns, q_data):
            try:
                valid_indices = ~np.isnan(df_fluct_data[i])
                clean_lag_data = lag_data[valid_indices]
                clean_fluct_data = df_fluct_data[i].dropna().values

                if len(clean_lag_data) >= 3 and len(clean_fluct_data) >= 3:
                    # Additional validation
                    if np.all(clean_fluct_data > 0) and np.all(clean_lag_data > 0):
                        C = np.polyfit(np.log10(clean_lag_data), np.log10(clean_fluct_data), 1)
                        
                        # Check if slope is reasonable
                        if not np.isnan(C[0]) and not np.isinf(C[0]):
                            slope_data.append(C[0])
                            tq_data.append(C[0] * j - 1)
                            valid_calculations += 1
                        else:
                            print(f"CPU {router}: Invalid slope for q={j}")
                    else:
                        print(f"CPU {router}: Non-positive values in log calculation for q={j}")
                else:
                    print(f"CPU {router}: Insufficient clean data for q={j}")
            except Exception as e:
                print(f"CPU {router}: Error calculating slope for q={j}: {str(e)}")
                continue

        if valid_calculations < len(q_data) * 0.5:  # Require at least 50% valid calculations
            print(f"CPU {router}: Too few valid slope calculations ({valid_calculations}/{len(q_data)})")
            return DEFAULT_METRIC_VALUE

        # Generate plots only if we have valid data
        try:
            generate_plots(df_fluct_data, lag_data, q_data, slope_data, tq_data, router)
        except Exception as e:
            print(f"CPU {router}: Failed to generate plots: {str(e)}")

        # Return the metric (with validation)
        if len(tq_data) > 3 and len(q_data) > 3:
            metric = tq_data[-3] / q_data[-3]
            if np.isnan(metric) or np.isinf(metric):
                print(f"CPU {router}: Invalid metric calculation")
                return DEFAULT_METRIC_VALUE
            return metric
        else:
            print(f"CPU {router}: Insufficient tq/q data for metric calculation")
            return DEFAULT_METRIC_VALUE

    except Exception as e:
        print(f"CPU {router}: Unexpected error in MFDFA: {str(e)}")
        return DEFAULT_METRIC_VALUE

def generate_plots(df_fluct_data, lag_data, q_data, slope_data, tq_data, router):
    """Generate MFDFA plots with error handling."""
    
    try:
        # Figure 1: Log-log plots
        f1 = plt.figure(1, figsize=(12, 8))
        plt.clf()
        
        plot_count = 0
        for i, (col, j) in enumerate(zip(df_fluct_data.columns, q_data)):
            if i < len(slope_data):  # Only plot if we have valid slope data
                valid_indices = ~np.isnan(df_fluct_data[col])
                clean_lag_data = lag_data[valid_indices]
                clean_fluct_data = df_fluct_data[col].dropna().values
                
                if len(clean_lag_data) >= 3 and len(clean_fluct_data) >= 3:
                    plt.plot(np.log10(clean_lag_data), np.log10(clean_fluct_data), 
                            lw=2.5, label=f'q={j:.1f}, h(q)={slope_data[i]:.2f}')
                    plot_count += 1
        
        if plot_count > 0:
            plt.ylabel('log (Fluctuation)', fontsize=12, weight='bold')
            plt.xlabel('log (Scale)', fontsize=12, weight='bold')
            plt.xticks(fontsize=12, weight='bold')
            plt.yticks(fontsize=12, weight='bold')
            plt.legend(loc='lower right', fontsize=8, prop=dict(weight='bold'))
            plt.tight_layout()
            f1.savefig(f"{graphs_dir}/f1_{router}.pdf", format="pdf", bbox_inches="tight")
        
        plt.close(f1)

    except Exception as e:
        print(f"CPU {router}: Error generating Figure 1: {str(e)}")

    try:
        # Figure 2: h(q) vs q
        if len(slope_data) > 0:
            f2 = plt.figure(router + 64, figsize=(10, 6))
            plt.clf()
            
            plt.plot(q_data[:len(slope_data)], slope_data, color='blue', lw=2, label='Data Dynamics')
            
            plt.ylabel('h(q)', fontsize=12, weight='bold')
            plt.xlabel('q', fontsize=12, weight='bold')
            plt.xticks(fontsize=12, weight='bold')
            plt.yticks(fontsize=12, weight='bold')
            plt.legend(fontsize=12, prop=dict(weight='bold'))
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            f2.savefig(f"{hq_dir}/hq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
            plt.close(f2)

    except Exception as e:
        print(f"CPU {router}: Error generating Figure 2: {str(e)}")

    try:
        # Figure 3: t(q) vs q
        if len(tq_data) > 0:
            f3 = plt.figure(router + 128, figsize=(10, 6))
            plt.clf()
            
            plt.plot(q_data[:len(tq_data)], tq_data, lw=2, color='blue', marker='o', markersize=4)
            
            plt.ylabel('τ(q)', fontsize=12, weight='bold')
            plt.xlabel('q', fontsize=12, weight='bold')
            plt.xticks(fontsize=12, weight='bold')
            plt.yticks(fontsize=12, weight='bold')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            f3.savefig(f"{tq_dir}/tq_vs_q_{router}.pdf", format="pdf", bbox_inches="tight")
            plt.close(f3)

    except Exception as e:
        print(f"CPU {router}: Error generating Figure 3: {str(e)}")

def calculate_tick_differences(tick_values):
    """Calculate differences with validation."""
    differences = []
    for i, ticks in enumerate(tick_values):
        if len(ticks) <= 1:
            print(f"CPU {i}: Insufficient tick data ({len(ticks)} ticks)")
            differences.append([])
        else:
            diff_array = np.diff(ticks)
            if len(diff_array) == 0:
                differences.append([])
            else:
                differences.append(diff_array.tolist())
    return differences

def final_function(hist):
    """Main function called from C++ with robust error handling."""
    
    print(f"final_function called with {len(hist)} CPU histories")
    
    if len(hist) < 64:
        print(f"Error: Expected 64 entries in hist, but got {len(hist)}.")
        return [1] * 64  # Return equal distribution instead of zeros

    # Compute differences for each CPU
    difference_arrays = calculate_tick_differences(hist)
    
    # Count CPUs with sufficient data
    valid_cpus = 0
    for i, differences in enumerate(difference_arrays):
        if len(differences) >= MIN_DATA_POINTS:
            valid_cpus += 1
    
    print(f"CPUs with sufficient data: {valid_cpus}/64")
    
    if valid_cpus == 0:
        print("Warning: No CPUs have sufficient data for MFDFA analysis")
        return [1] * 64  # Return equal distribution

    # Process each CPU
    for i in range(len(difference_arrays)):
        if len(difference_arrays[i]) == 0:
            print(f"CPU {i}: No data available")
            buffer[i] = DEFAULT_METRIC_VALUE
            continue
            
        if len(difference_arrays[i]) < MIN_DATA_POINTS:
            print(f"CPU {i}: Insufficient data ({len(difference_arrays[i])} points)")
            buffer[i] = DEFAULT_METRIC_VALUE
            continue
            
        # Run MFDFA analysis
        buffer[i] = mfdfa(difference_arrays[i], 1, mew_5000_15000, i)

    print("Buffer values (before normalization):")
    for i, val in enumerate(buffer):
        if i % 8 == 0:
            print()
        print(f"{i:2d}:{val:6.3f}", end=" ")
    print()
    
    # Convert to numpy array and handle edge cases
    buffer_array = np.array(buffer)
    
    # Replace any remaining NaNs or infinities
    buffer_array = np.nan_to_num(buffer_array, nan=DEFAULT_METRIC_VALUE, 
                                 posinf=DEFAULT_METRIC_VALUE, neginf=DEFAULT_METRIC_VALUE)
    
    # Ensure all values are positive
    buffer_array = np.maximum(buffer_array, 0.001)  # Minimum positive value
    
    # Calculate sum and normalize
    sum_of_elements = np.sum(buffer_array)
    
    if sum_of_elements <= 0:
        print("Error: Sum of buffer elements is non-positive, returning equal distribution")
        return [1] * 64

    # Compute normalized ratios
    ratio_array = (buffer_array * 64) / sum_of_elements
    
    # Convert to integers with proper rounding
    int_buffer = []
    for val in ratio_array:
        int_val = max(0, int(round(val)))  # Ensure non-negative
        int_buffer.append(int_val)
    
    # Ensure sum equals 64 (handle rounding errors)
    current_sum = sum(int_buffer)
    if current_sum != 64:
        diff = 64 - current_sum
        # Add/subtract difference to/from the largest elements
        if diff > 0:
            # Add to largest elements
            sorted_indices = np.argsort(ratio_array)[::-1]
            for i in range(abs(diff)):
                int_buffer[sorted_indices[i % len(sorted_indices)]] += 1
        else:
            # Subtract from largest elements (but keep >= 0)
            sorted_indices = np.argsort(ratio_array)[::-1]
            for i in range(abs(diff)):
                if int_buffer[sorted_indices[i % len(sorted_indices)]] > 0:
                    int_buffer[sorted_indices[i % len(sorted_indices)]] -= 1
    
    print("Final buffer allocation:")
    for i, val in enumerate(int_buffer):
        if i % 8 == 0:
            print()
        print(f"{i:2d}:{val:2d}", end=" ")
    print(f"\nTotal allocation: {sum(int_buffer)}")
    
    return int_buffer