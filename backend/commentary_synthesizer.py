import pandas as pd
import random
import os

class CommentarySynthesizer:
    def __init__(self):
        # Calculate absolute paths relative to this script's location
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.processed_dir = os.path.join(self.base_dir, "data", "processed")

        self.personas = {
            "Harsha Bhogle": {
                "dot": ["Sensible cricket. Just tucks it away.", "No run there, beautifully fields it.", "Good line, good length. Inside channel."],
                "single": ["He plays it late, picks up a comfortable single.", "Just pushes it into the gap for one.", "Uses the pace well to rotate the strike."],
                "four": ["Oh, elegant! That raced away to the boundary!", "Pure timing! You don't need power when you have class like that.", "Traced along the turf, gorgeous boundary!"],
                "six": ["Smashed! That is high, wide, and handsome!", "Clean as a whistle! Into the second tier!", "He's picked the bones out of that one! Six!"],
                "wicket": ["Oh, he's gone! An absolute beauty!", "Shattered! Stumps are everywhere. Brilliant bowling.", "In the air... and taken! Big blow for the batting side."]
            },
            "Ravi Shastri": {
                "dot": ["Good solid defense there.", "Well bowled! Right in the blockhole.", "Beaten! Great comeback from the bowler."],
                "single": ["Just a single, keeps the scoreboard ticking.", "Pushed into the deep for a run.", "Smart cricket, take the single."],
                "four": ["Tracer bullet! Gone like a tracer bullet to the fence!", "Crack! That went like a rocket!", "Up and over! One bounce into the boundary."],
                "six": ["That is massive! He's hit that into orbit!", "That's gone all the way! Huge hit!", "In the air... and it's cleared the ropes! Maximum!"],
                "wicket": ["Edged and taken! He's got him!", "Clean bowled! The crowd goes silent!", "Gone! Big, big wicket here! Absolutely crucial!"]
            }
        }

    def generate_target_text(self, row: pd.Series, persona: str) -> str:
        templates = self.personas[persona]
        if row['is_wicket']:
            return random.choice(templates['wicket'])
        
        runs = row['runs_scored']
        if runs == 0:
            return random.choice(templates['dot'])
        elif runs == 1:
            return random.choice(templates['single'])
        elif runs in [4, 5]:
            return random.choice(templates['four'])
        elif runs >= 6:
            return random.choice(templates['six'])
        else:
            return f"Pushed away for {runs} runs."

    def build_training_corpus(self, input_csv: str, output_csv: str):
        input_path = os.path.join(self.processed_dir, input_csv)
        df = pd.read_csv(input_path)
        
        expanded_rows = []
        for _, row in df.iterrows():
            row_harsha = row.copy()
            row_harsha['commentary_output'] = self.generate_target_text(row, "Harsha Bhogle")
            row_harsha['llm_input_prompt'] = f"Style: Harsha Bhogle | {row['llm_input_prompt']}"
            expanded_rows.append(row_harsha)
            
            row_ravi = row.copy()
            row_ravi['commentary_output'] = self.generate_target_text(row, "Ravi Shastri")
            row_ravi['llm_input_prompt'] = f"Style: Ravi Shastri | {row['llm_input_prompt']}"
            expanded_rows.append(row_ravi)

        final_df = pd.DataFrame(expanded_rows)
        final_path = os.path.join(self.processed_dir, output_csv)
        final_df.to_csv(final_path, index=False)
        print(f"Dataset successfully synthesized with personas! Saved {len(final_df)} lines to {final_path}")

if __name__ == "__main__":
    synthesizer = CommentarySynthesizer()
    synthesizer.build_training_corpus("processed_prompts.csv", "final_train_dataset.csv")