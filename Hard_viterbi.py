import random 

class encoder:
    def __init__(self, start_state='00'):
        self.current_state = start_state

        # (curr_state,input_bit): (next_state,output_bits)
        self.state_table = {
            ('00', 0): ('00', '00'),
            ('00', 1): ('10', '11'),
            ('01', 0): ('00', '01'),
            ('01', 1): ('10', '10'),
            ('10', 0): ('01', '11'),
            ('10', 1): ('11', '00'),
            ('11', 0): ('01', '10'),
            ('11', 1): ('11', '01'),
        }

    def step(self, input_bit):
        next_state, output_bits = self.state_table[(self.current_state, input_bit)]
        
        self.current_state = next_state
        
        return output_bits

    def encode(self, bit_sequence):
        encoded_output = []
        for bit in bit_sequence:
            encoded_output.append(self.step(bit))
        return encoded_output
    
class decoder:
    def __init__(self):

        # (curr_state,input_bit): (next_state,output_bits)
        self.state_table = {
            ('00', 0): ('00', '00'),
            ('00', 1): ('10', '11'),
            ('01', 0): ('00', '01'),
            ('01', 1): ('10', '10'),
            ('10', 0): ('01', '11'),
            ('10', 1): ('11', '00'),
            ('11', 0): ('01', '10'),
            ('11', 1): ('11', '01'),
        }

        self.states = ['00', '01', '10', '11']

    def hamming_distance(self,state_op,received_parity):
        return sum( b1 != b2 for b1,b2 in zip(state_op,received_parity))
    # zip creates a tuple of the first MSB of the 2 strings and LSB of the strings and we return the number of diffrering bits 
    # for each bit in parity 

    def decode(self, received_symbol):
        path_metrics = {state: float('inf') for state in self.states}
        path_metrics['00'] = 0

        survivor_path = {state: [] for state in self.states}
        survivor_states = {state: ['00'] for state in self.states}
        trellis_history = [path_metrics.copy()]

        for recieved_parity in received_symbol:

            next_metrics = {state: float('inf') for state in self.states}
            next_paths = {state: [] for state in self.states}
            next_states = {state: [] for state in self.states}

            # loop through every possbile transition from current state 
            for (curr_state, input_bit), (next_state, output_bits) in self.state_table.items():
                
                # If the current state is currently unreachable, skip it
                if path_metrics[curr_state] == float('inf'):
                    continue

                branch_metric = self.hamming_distance(recieved_parity, output_bits)
                candidate_cost = path_metrics[curr_state] + branch_metric

                # if cost to reach the next state from current state lesser
                # than cost of reaching this state from any other current state than update
                if candidate_cost < next_metrics[next_state]:
                    next_metrics[next_state] = candidate_cost
                    next_paths[next_state] = survivor_path[curr_state] + [input_bit] # next_path = input bits that made us get
                    # to the state + input bit required for next state
                    next_states[next_state] = survivor_states[curr_state] + [next_state] #track state history

            path_metrics = next_metrics # replace old dictionary with new expande one 
            survivor_path = next_paths
            survivor_states = next_states 
            trellis_history.append(path_metrics.copy())

        best_final_state = min(path_metrics, key=path_metrics.get)
        final_decoded_bits = survivor_path[best_final_state]
        final_survivor_states = survivor_states[best_final_state]

        self.display_trellis(trellis_history, final_survivor_states)

        print(f"Survivor Path (States) : {' -> '.join(final_survivor_states)}")
        print(f"Decoded Sequence (Bits): {final_decoded_bits}")
        
        return final_decoded_bits

    def display_trellis(self, trellis_history, survivor_states):
            print("\n")
            print(" TRELLIS DIAGRAM (Path Metrics per State)")
            print(" '*' indicates the winning survivor path")
            
            header = "State |"
            for t in range(len(trellis_history)):
                header += f"  t={t}  |"
            print(header)
            print("-" * len(header))

            for state in self.states:
                row_str = f"  {state}  |"
                for t, step_metrics in enumerate(trellis_history):
                    cost = step_metrics[state]
                    is_survivor = (state == survivor_states[t])
                    
                    if cost == float('inf'):
                        cost_str = " INF "
                    else:
                        cost_str = f"  {cost}  "
                    
                    if is_survivor:
                        cost_str = f" *{cost}* "
                        
                    row_str += f"{cost_str}|"
                print(row_str)


def run_simulation(input_bits, num_trials=100, noise_prob=0.04):
    total_ber = 0
    enc = encoder(start_state='00')
    dec = decoder()
    
    for _ in range(num_trials):
        tx_symbols = enc.encode(input_bits)

        rx_symbols = []
        for symbol in tx_symbols:
            noisy_sym = ""
            for bit in symbol:
                if random.random() < noise_prob:
                    noisy_sym += '1' if bit == '0' else '0'
                else:
                    noisy_sym += bit
            rx_symbols.append(noisy_sym)
            
        decoded = dec.decode(rx_symbols)
        
        errors = sum(d != i for d, i in zip(decoded, input_bits))
        total_ber += (errors / len(input_bits)) * 100
        
    return total_ber / num_trials

short_input = [random.choice([0,1]) for _ in range(10)]
avg_short_ber = run_simulation(short_input, num_trials=100, noise_prob=0.04)

long_input = [random.choice([0, 1]) for _ in range(500)]
avg_long_ber = run_simulation(long_input, num_trials=100, noise_prob=0.04)

print(f"Average BER for Short Sequence (7 bits)  : {avg_short_ber:.2f}%")
print(f"Average BER for Long Sequence (500 bits) : {avg_long_ber:.2f}%")