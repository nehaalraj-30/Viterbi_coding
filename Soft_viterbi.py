import random 

class encoder:
    def __init__(self, start_state='00'):
        self.current_state = start_state
        self.state_table = {
            ('00', 0): ('00', '00'), ('00', 1): ('10', '11'),
            ('01', 0): ('00', '01'), ('01', 1): ('10', '10'),
            ('10', 0): ('01', '11'), ('10', 1): ('11', '00'),
            ('11', 0): ('01', '10'), ('11', 1): ('11', '01'),
        }

    def step(self, input_bit):
        next_state, output_bits = self.state_table[(self.current_state, input_bit)]
        self.current_state = next_state
        return output_bits

    def encode(self, bit_sequence):
        return [self.step(bit) for bit in bit_sequence]
    
class decoder:
    def __init__(self):
        self.state_table = {
            ('00', 0): ('00', '00'), ('00', 1): ('10', '11'),
            ('01', 0): ('00', '01'), ('01', 1): ('10', '10'),
            ('10', 0): ('01', '11'), ('10', 1): ('11', '00'),
            ('11', 0): ('01', '10'), ('11', 1): ('11', '01'),
        }
        self.states = ['00', '01', '10', '11']

    
    def euclidean_distance(self, ideal_bits, received_voltages):
        """Calculates the squared physical distance between ideal voltages and received noisy voltages."""
        # 0 = -1V and 1 = +1V
        ideal_voltages = [-1.0 if b == '0' else 1.0 for b in ideal_bits]
        
        # Calculate (Rx1 - Ideal1)^2 + (Rx2 - Ideal2)^2
        distance = sum((r - i)**2 for r, i in zip(received_voltages, ideal_voltages))
        return distance

    def decode(self, received_signals):
        path_metrics = {state: float('inf') for state in self.states}
        path_metrics['00'] = 0

        survivor_path = {state: [] for state in self.states}
        survivor_states = {state: ['00'] for state in self.states}
        trellis_history = [path_metrics.copy()]

        for rx_voltages in received_signals:
            next_metrics = {state: float('inf') for state in self.states}
            next_paths = {state: [] for state in self.states}
            next_states = {state: [] for state in self.states}

            for (curr_state, input_bit), (next_state, output_bits) in self.state_table.items():
                if path_metrics[curr_state] == float('inf'):
                    continue

              
                branch_metric = self.euclidean_distance(output_bits, rx_voltages)
                candidate_cost = path_metrics[curr_state] + branch_metric

                if candidate_cost < next_metrics[next_state]:
                    next_metrics[next_state] = candidate_cost
                    next_paths[next_state] = survivor_path[curr_state] + [input_bit] 
                    next_states[next_state] = survivor_states[curr_state] + [next_state] 

            path_metrics = next_metrics 
            survivor_path = next_paths
            survivor_states = next_states 
            trellis_history.append(path_metrics.copy())

        best_final_state = min(path_metrics, key=path_metrics.get)
        final_decoded_bits = survivor_path[best_final_state]
        final_survivor_states = survivor_states[best_final_state]

        self.display_trellis(trellis_history, final_survivor_states)
        
        return final_decoded_bits


    def display_trellis(self, trellis_history, survivor_states):
        print("\n--- TRELLIS DIAGRAM (Soft Decision Path Metrics) ---")
        header = "State |"
        for t in range(len(trellis_history)):
            header += f"   t={t}   |"
        print(header)
        print("-" * len(header))

        for state in self.states:
            row_str = f"  {state}  |"
            for t, step_metrics in enumerate(trellis_history):
                cost = step_metrics[state]
                is_survivor = (state == survivor_states[t])
                
                if cost == float('inf'):
                    cost_str = "   INF   "
                else:
                    cost_str = f"  {cost:4.1f}   "
                
                if is_survivor:
                    cost_str = f"*{cost:4.1f}* "
                    
                row_str += f"{cost_str[:9]}|"
            print(row_str)


encoder = encoder(start_state='00')
decoder = decoder()

input_data = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1]
output_data = encoder.encode(input_data)

print(f"Original Input : {input_data}")
print(f"Encoded Bits   : {output_data}")


transmitted_signals = []
for symbol in output_data:
    analog_pair = tuple(-1.0 if bit == '0' else 1.0 for bit in symbol)
    transmitted_signals.append(analog_pair)

noise_std_dev = 0.8  
received_analog_data = []

print("\nReceived Analog Signals (Voltage + Noise):")
for v1, v2 in transmitted_signals:
    rx1 = v1 + random.gauss(0, noise_std_dev)
    rx2 = v2 + random.gauss(0, noise_std_dev)
    received_analog_data.append((rx1, rx2))
    print(f"({rx1:+.2f}, {rx2:+.2f})", end=" ")
print("\n")

decoded_data = decoder.decode(received_analog_data)

errors = sum(d != i for d, i in zip(decoded_data, input_data))
Ber = (errors / len(input_data)) * 100

print(f"FINAL BER = {Ber:.2f}% (Soft Decision)")
