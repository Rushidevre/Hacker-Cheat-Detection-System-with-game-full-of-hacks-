import joblib
import numpy as np
import pandas as pd
from data_collector import insert_gameplay_record

class BotDetector:
    def __init__(self, model_path='model.pkl'):
        """Initialize the bot detector with trained model"""
        try:
            self.model = joblib.load(model_path)
            print(f"✅ Model loaded successfully from {model_path}")
        except FileNotFoundError:
            print(f"❌ Model file not found at {model_path}")
            print("Please train the model first using train_model.py")
            self.model = None
    
    def rule_based_check(self, reaction_time, accuracy, movement_speed, clicks_per_second):
        """
        Rule-based detection for obvious bots
        Returns: ("BOT (Rule Based)", confidence) or None
        """
        # Superhuman reaction time + perfect accuracy = definite bot
        if reaction_time < 0.08 and accuracy > 0.95:
            return "BOT (Rule Based)", 1.0
        
        # Extremely high clicks per second
        if clicks_per_second > 12:
            return "BOT (Rule Based)", 0.9
        
        # Impossible combination of stats
        if reaction_time < 0.1 and accuracy > 0.98 and movement_speed > 1000:
            return "BOT (Rule Based)", 0.95
        
        return None, 0.0
    
    def ml_predict(self, reaction_time, accuracy, movement_speed, clicks_per_second):
        """
        ML-based prediction
        Returns: ("BOT" or "HUMAN", confidence)
        """
        if self.model is None:
            return "MODEL_ERROR", 0.0
        
        # Prepare features
        features = pd.DataFrame([{
            'reaction_time': reaction_time,
            'accuracy': accuracy,
            'movement_speed': movement_speed,
            'clicks_per_second': clicks_per_second
        }])
        
        # Make prediction
        prediction = self.model.predict(features)[0]
        probabilities = self.model.predict_proba(features)[0]
        
        # Get confidence
        confidence = max(probabilities)
        
        # Convert prediction to label
        result = "BOT" if prediction == 1 else "HUMAN"
        
        return result, confidence
    
    def predict_player(self, reaction_time, accuracy, movement_speed, clicks_per_second):
        """
        Main prediction function that combines rule-based and ML approaches
        Returns: dict with prediction details
        """
        # First check with rules
        rule_result, rule_confidence = self.rule_based_check(
            reaction_time, accuracy, movement_speed, clicks_per_second
        )
        
        if rule_result:
            return {
                'prediction': rule_result,
                'confidence': rule_confidence,
                'method': 'Rule-based',
                'features': {
                    'reaction_time': reaction_time,
                    'accuracy': accuracy,
                    'movement_speed': movement_speed,
                    'clicks_per_second': clicks_per_second
                }
            }
        
        # Use ML model
        ml_result, ml_confidence = self.ml_predict(
            reaction_time, accuracy, movement_speed, clicks_per_second
        )
        
        return {
            'prediction': ml_result,
            'confidence': ml_confidence,
            'method': 'Machine Learning',
            'features': {
                'reaction_time': reaction_time,
                'accuracy': accuracy,
                'movement_speed': movement_speed,
                'clicks_per_second': clicks_per_second
            }
        }
    
    def analyze_player_batch(self, player_data):
        """
        Analyze multiple gameplay sessions for a player
        player_data: list of dicts with gameplay features
        Returns: dict with batch analysis
        """
        results = []
        bot_count = 0
        human_count = 0
        
        for data in player_data:
            result = self.predict_player(
                data['reaction_time'],
                data['accuracy'],
                data['movement_speed'],
                data['clicks_per_second']
            )
            results.append(result)
            
            if 'BOT' in result['prediction']:
                bot_count += 1
            else:
                human_count += 1
        
        # Overall assessment
        total_sessions = len(results)
        bot_percentage = (bot_count / total_sessions) * 100
        
        if bot_percentage >= 70:
            overall_assessment = "LIKELY_BOT"
        elif bot_percentage >= 30:
            overall_assessment = "SUSPICIOUS"
        else:
            overall_assessment = "LIKELY_HUMAN"
        
        return {
            'total_sessions': total_sessions,
            'bot_sessions': bot_count,
            'human_sessions': human_count,
            'bot_percentage': bot_percentage,
            'overall_assessment': overall_assessment,
            'session_results': results
        }
    
    def save_detection_result(self, player_id, reaction_time, accuracy, movement_speed, clicks_per_second, prediction):
        """Save detection result to database"""
        is_bot = 1 if 'BOT' in prediction else 0
        insert_gameplay_record(
            player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot
        )

# Test function
def test_detector():
    """Test the bot detector with sample data"""
    detector = BotDetector()
    
    # Test cases
    test_cases = [
        # (reaction_time, accuracy, movement_speed, clicks_per_second, expected_type)
        (0.05, 0.98, 1100, 14, "Bot"),  # Clear bot
        (0.3, 0.7, 500, 5, "Human"),    # Clear human
        (0.15, 0.85, 600, 8, "Suspicious"),  # Borderline
    ]
    
    print("🧪 Testing Bot Detector")
    print("=" * 40)
    
    for i, (rt, acc, speed, cps, expected) in enumerate(test_cases, 1):
        result = detector.predict_player(rt, acc, speed, cps)
        print(f"\nTest {i} ({expected}):")
        print(f"  Features: RT={rt}, ACC={acc}, SPEED={speed}, CPS={cps}")
        print(f"  Prediction: {result['prediction']}")
        print(f"  Confidence: {result['confidence']:.3f}")
        print(f"  Method: {result['method']}")

if __name__ == "__main__":
    test_detector()
