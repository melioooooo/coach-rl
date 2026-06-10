import os
import json
import carball
import pandas as pd

def main():
    replay_path = "replays/SHORT_SAMPLE.replay"
    output_json_path = "replays/SHORT_SAMPLE.json"
    
    if not os.path.exists(replay_path):
        print(f"Error: {replay_path} not found.")
        return
        
    print(f"Analyzing {replay_path}...")
    try:
        # Perform decompilation and analysis
        analysis_manager = carball.analyze_replay_file(replay_path)
        
        # 1. Extract JSON data
        print("Extracting JSON data...")
        json_data = analysis_manager.get_json_data()
        
        # Save raw JSON to file
        print(f"Saving raw JSON to {output_json_path}...")
        with open(output_json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
            
        print("JSON data saved successfully.")
        
        # Print basic game metadata
        game_meta = json_data.get("game", {})
        print("\n--- Game Metadata ---")
        print(f"Map: {game_meta.get('map', 'Unknown')}")
        print(f"Goals count: {len(json_data.get('goals', []))}")
        print(f"Demolitions count: {len(json_data.get('demos', []))}")
        
        # Print player names and teams
        print("\n--- Players ---")
        players = json_data.get("players", [])
        for p in players:
            name = p.get("name", "Unknown")
            is_orange = p.get("isOrange", False)
            team = "Orange" if is_orange else "Blue"
            print(f"- {name} ({team})")
            # Print some basic stats if available
            stats = p.get("stats", {})
            boost_stats = stats.get("boost", {})
            print(f"  Boost collected: {boost_stats.get('boostCollected', 0)}")
            print(f"  Boost consumed: {boost_stats.get('boostUsage', 0)}")
            
        # 2. Extract DataFrame data
        print("\nExtracting Pandas DataFrame...")
        df = analysis_manager.get_data_frame()
        print(f"DataFrame successfully extracted! Shape: {df.shape}")
        print("\nColumns (first 10):")
        # MultiIndex columns, print the top level
        print(list(df.columns.levels[0]) if hasattr(df.columns, 'levels') else list(df.columns)[:10])
        
    except Exception as e:
        print(f"An error occurred during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
