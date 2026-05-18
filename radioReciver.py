import numpy as np
import matplotlib.pyplot as plt
import serial
import time

def import_data(COM_PORT, NUM_SAMPLES):
    """"Imports data from a serial port and saves it as an array

    Parameters:
        COM_PORT: the specific port it will read from
        NUM_SAMPLES: the total number of trials.
    
    Returns:
        data: Data in the form testnumber, value 1, value 2, value 3, value 4 
    """
 
    # Initialize an empty list to store the data
    data = np.array([])
    try:
        # Open the serial port
        with serial.Serial(COM_PORT, 115200, timeout=1) as ser:
            print(f"Connected to {COM_PORT}.")
            print(f"Logging {NUM_SAMPLES} samples...")
    
            # Read and log data
            while len(data) < NUM_SAMPLES:
                line = ser.readline().decode('utf-8').strip()
                start_time = time.time()            
                data.append(int(line))
    
            print("Data logging complete.")
    
    except serial.SerialException as e:
        print(f"Error: {e}")

    # Delete testnumber
    data = np.delete(data, 0, 1)
    return data
 
def Friss(Pr_d, Pr_d0):
    """Friss equation converts signal strength to distance

    Parameters:
        Pr_d: Array of signal strength at each receiver in dB
        Pr_d0: Array of signal strength 1m from each receiver in dB
    """
    return 10**(((Pr_d0 - Pr_d)/15.5))

def estimate_positions(position_of_transmitters, d, k):
    """Estimates the position of the receiver

    Parameters:
        position_of_transmitters: Locations of transmitters from centre of room in m
        d: Distances from transmitter to receiver
        k: R-squared value from transmitters

    Returns:
        estimated_positions: Expected position of receiver for each trial
    """
    estimated_positions = []
    for row in d:
        A = np.zeros((len(position_of_transmitters), 2))
        b = np.zeros(len(position_of_transmitters))
        for i in range(len(position_of_transmitters)):
            A[i-1, :] = 2 * (position_of_transmitters[i, :] - position_of_transmitters[0, :])
            b[i - 1] = row[0]**2 - row[i]**2 + k[i] - k[0]
        position_estimate = np.linalg.lstsq(A, b, rcond=None)[0]
        estimated_positions.append(position_estimate)

    return estimated_positions

def display_data(x, y, mean_position):
    """Displays the data on the graph

    Parameters:
        x: x position of transmitters
        y: y position of transmitters
        mean_position: Expected point of receiver
    """
    plt.plot(x, y, 's', markersize=12)
    plt.plot(mean_position[0], mean_position[1], "o", markersize=12)
    plt.annotate("Estimated point", xy=(mean_position[0], mean_position[1]), xytext=(mean_position[0]+0.5, mean_position[1]+5))
    plt.xlabel("x axis per m")
    plt.ylabel("y axis per m")
    plt.grid(True)
    plt.show()

# Define constants
roomsize_x_dimension = [-6, 6]
roomsize_y_dimension = [-5, 5]
trials = 25
COM_PORT = 'COM5'  
NUM_SAMPLES = 400  
# d0 is 1 meter from receiver
d0 = int(1) 

# Variables to change upon inspection of room
position_of_transmitters = np.array([[-5, -5], [5, -5], [-5, 5], [5, 5]])
x = position_of_transmitters[:, 0]
y = position_of_transmitters[:, 1]
k = x**2 + y**2

random_array = np.random.randint(-80, -49, size=(25, 4))
#fiftys=np.full((25, 4), -50)
Pr_d = random_array
Pr_d0 = int(-40)

# Generate array of distances using Friss equation
d = np.array([Friss(Pr_d[i], Pr_d0) for i in range(len(Pr_d))])

# Use position calculation with least square method to find distances
estimated_positions = estimate_positions(position_of_transmitters, d, k)
mean_position = np.mean(estimated_positions, axis=0)
print(f"Mean position is {mean_position}")

# Display data on graph
display_data(x, y, mean_position)