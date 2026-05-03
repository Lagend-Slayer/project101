import torch
from torchvision import models, transforms
from PIL import Image

class AIModel:
    def __init__(self):
        # Force CPU execution for low-resource environments (e.g., Dell OptiPlex 780)
        self.device = torch.device("cpu")
        try:
            # Use MobileNetV2 as it's highly optimized for mobile/low-resource CPUs
            base_model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
            base_model.eval()
            base_model.to(self.device)
            
            # Apply Dynamic Quantization to reduce model size and speed up CPU inference
            # Quantizing Linear layers (classifier) yields memory/speed benefits without complex static calibration
            self.model = torch.quantization.quantize_dynamic(
                base_model, {torch.nn.Linear}, dtype=torch.qint8
            )
            
            self.model_loaded = True
        except Exception as e:
            print(f"Failed to load AI model: {e}")
            self.model_loaded = False

        # Reduce input size to 128x128 to drastically cut down MAC operations
        self.transform = transforms.Compose([
            transforms.Resize((128, 128)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    def predict(self, image_path):
        if not self.model_loaded:
            return 0.5  # Return neutral score if model failed to load

        try:
            image = Image.open(image_path).convert('RGB')
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                output = self.model(input_tensor)
                
            # Simulate a real vs AI probability using the output logits (heuristic proxy)
            probabilities = torch.nn.functional.softmax(output[0], dim=0)
            top_prob = torch.max(probabilities).item()
            
            # Simulated logic: if top probability is very high, it might be an AI artifact
            ai_score = min(max((top_prob * 1.5) - 0.2, 0.1), 0.95)
            
            return ai_score
        except Exception as e:
            print(f"Prediction error: {e}")
            return 0.5
