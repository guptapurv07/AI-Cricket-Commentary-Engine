import json
import pandas as pd
import os

class ByteForcePrototype:
    def __init__(self):
        # Calculate absolute paths relative to this script's location
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.raw_dir = os.path.join(self.base_dir, "data", "raw_cricsheet")
        self.processed_dir = os.path.join(self.base_dir, "data", "processed")
        
        # Ensure directories exist
        os.makedirs(self.raw_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)

    def load_match_json(self, filename: str) -> dict:
        filepath = os.path.join(self.raw_dir, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Missing file! Please make sure your raw data is placed at: {filepath}")
        with open(filepath, 'r') as file:
            return json.load(file)

    def extract_deliveries(self, match_data: dict) -> pd.DataFrame:
        flattened_data = []
        innings_list = match_data.get('innings', [])
        
        for inning in innings_list:
            inning_details = inning.get('1st innings', {}) or inning.get('2nd innings', {})
            deliveries = inning_details.get('deliveries', [])
            
            current_runs = 0
            wickets_down = 0

            for ball_event in deliveries:
                for ball_num, ball_data in ball_event.items():
                    runs_batter = ball_data.get('runs', {}).get('batter', 0)
                    runs_extras = ball_data.get('runs', {}).get('extras', 0)
                    total_runs = runs_batter + runs_extras
                    
                    current_runs += total_runs
                    
                    is_wicket = 'wicket' in ball_data
                    if is_wicket:
                        wickets_down += 1

                    row = {
                        'over_ball': ball_num,
                        'batter': ball_data.get('batter'),
                        'bowler': ball_data.get('bowler'),
                        'runs_scored': total_runs,
                        'is_wicket': is_wicket,
                        'wicket_kind': ball_data.get('wicket', {}).get('kind', 'None') if is_wicket else 'None',
                        'current_score': current_runs,
                        'wickets_down': wickets_down
                    }
                    
                    over_number = int(float(ball_num))
                    row['is_death_over'] = over_number >= 16
                    row['pressure_index'] = "HIGH" if (row['is_death_over'] or wickets_down > 5) else "LOW"

                    prompt = f"Over {row['over_ball']} | {row['bowler']} to {row['batter']} | "
                    if is_wicket:
                        prompt += f"WICKET: {row['wicket_kind']} | "
                    else:
                        prompt += f"Runs: {row['runs_scored']} | "
                    
                    prompt += f"Score: {row['current_score']}/{row['wickets_down']} | Pressure: {row['pressure_index']}"
                    
                    row['llm_input_prompt'] = prompt
                    flattened_data.append(row)

        return pd.DataFrame(flattened_data)

    def process_and_save(self, input_filename: str, output_filename: str):
        raw_data = self.load_match_json(input_filename)
        df = self.extract_deliveries(raw_data)
        
        output_path = os.path.join(self.processed_dir, output_filename)
        df.to_csv(output_path, index=False)
        print(f"Success! Engineered {len(df)} deliveries. Saved to {output_path}")

if __name__ == "__main__":
    prototype = ByteForcePrototype()
    prototype.process_and_save("sample_match.json", "processed_prompts.csv")