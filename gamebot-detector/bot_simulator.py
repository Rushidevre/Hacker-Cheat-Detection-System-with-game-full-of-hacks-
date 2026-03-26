import random
from data_collector import init_database, insert_gameplay_record

def generate_bot_data(num_samples=200):
    """Generate bot gameplay data"""
    bot_data = []
    
    for i in range(num_samples):
        player_id = f"bot_{i+1:03d}"
        
        # Bot characteristics - superhuman performance
        reaction_time = round(random.uniform(0.01, 0.08), 3)  # Very fast reaction
        accuracy = round(random.uniform(0.95, 1.0), 3)  # Near perfect accuracy
        movement_speed = round(random.uniform(800, 1200), 2)  # Very fast movement
        clicks_per_second = round(random.uniform(8, 15), 2)  # Extremely high CPS
        
        bot_data.append({
            'player_id': player_id,
            'reaction_time': reaction_time,
            'accuracy': accuracy,
            'movement_speed': movement_speed,
            'clicks_per_second': clicks_per_second,
            'is_bot': 1
        })
    
    return bot_data

def generate_human_data(num_samples=200):
    """Generate human gameplay data"""
    human_data = []
    
    for i in range(num_samples):
        player_id = f"human_{i+1:03d}"
        
        # Human characteristics - realistic performance
        reaction_time = round(random.uniform(0.2, 0.5), 3)  # Normal human reaction
        accuracy = round(random.uniform(0.5, 0.85), 3)  # Good but not perfect accuracy
        movement_speed = round(random.uniform(300, 700), 2)  # Normal movement speed
        clicks_per_second = round(random.uniform(3, 7), 2)  # Normal CPS
        
        human_data.append({
            'player_id': player_id,
            'reaction_time': reaction_time,
            'accuracy': accuracy,
            'movement_speed': movement_speed,
            'clicks_per_second': clicks_per_second,
            'is_bot': 0
        })
    
    return human_data

def populate_database():
    """Populate database with simulated bot and human data"""
    print("Initializing database...")
    init_database()
    
    print("Generating bot data...")
    bot_samples = generate_bot_data(200)
    
    print("Generating human data...")
    human_samples = generate_human_data(200)
    
    print("Inserting bot records...")
    for bot in bot_samples:
        insert_gameplay_record(
            bot['player_id'],
            bot['reaction_time'],
            bot['accuracy'],
            bot['movement_speed'],
            bot['clicks_per_second'],
            bot['is_bot']
        )
    
    print("Inserting human records...")
    for human in human_samples:
        insert_gameplay_record(
            human['player_id'],
            human['reaction_time'],
            human['accuracy'],
            human['movement_speed'],
            human['clicks_per_second'],
            human['is_bot']
        )
    
    print(f"Successfully populated database with {len(bot_samples)} bot samples and {len(human_samples)} human samples!")
    
    # Print sample data for verification
    print("\nSample bot data:")
    for i, bot in enumerate(bot_samples[:3]):
        print(f"  {bot['player_id']}: RT={bot['reaction_time']}, ACC={bot['accuracy']}, SPEED={bot['movement_speed']}, CPS={bot['clicks_per_second']}")
    
    print("\nSample human data:")
    for i, human in enumerate(human_samples[:3]):
        print(f"  {human['player_id']}: RT={human['reaction_time']}, ACC={human['accuracy']}, SPEED={human['movement_speed']}, CPS={human['clicks_per_second']}")

if __name__ == "__main__":
    populate_database()
