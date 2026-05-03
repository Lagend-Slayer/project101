import cv2
import os
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
from PIL.ExifTags import TAGS
from app.models.ai_model import AIModel

class ImageAnalyzer:
    def __init__(self):
        self.ai_model = AIModel()

    def check_exif(self, image_path):
        try:
            image = Image.open(image_path)
            exif_data = image.getexif()
            if not exif_data:
                return False, "No EXIF data found. High probability of AI generation or editing."
            
            exif_dict = {}
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                exif_dict[tag] = value
                
            # Check for common camera markers
            if "Make" in exif_dict or "Model" in exif_dict or "Software" in exif_dict:
                return True, "Valid EXIF data (Camera Make/Model) found."
            
            return False, "EXIF data present but lacks typical camera identifiers."
        except Exception as e:
            return False, f"Error reading EXIF: {str(e)}"

    def check_noise(self, image_path):
        try:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return 0.5, "Could not read image for noise analysis."
            
            variance = cv2.Laplacian(img, cv2.CV_64F).var()
            
            if variance < 50:
                score = 0.8  # 80% AI probability (very smooth)
                msg = f"Low variance ({variance:.2f}). Unnaturally smooth, typical of AI generation."
            elif variance > 500:
                score = 0.2  # Real
                msg = f"High variance ({variance:.2f}). Natural noise patterns."
            else:
                score = 0.4
                msg = f"Medium variance ({variance:.2f}). Inconclusive noise."
                
            return score, msg
        except Exception as e:
            return 0.5, f"Error analyzing noise: {str(e)}"

    def perform_ela(self, image_path):
        """Error Level Analysis (ELA) to detect compression artifacts or lack thereof."""
        try:
            original = Image.open(image_path).convert('RGB')
            # Save temporary compressed image
            temp_path = "temp_ela.jpg"
            original.save(temp_path, 'JPEG', quality=90)
            compressed = Image.open(temp_path)
            
            # Absolute difference
            ela_img = ImageChops.difference(original, compressed)
            extrema = ela_img.getextrema()
            max_diff = max([ex[1] for ex in extrema])
            if max_diff == 0:
                max_diff = 1
            scale = 255.0 / max_diff
            ela_img = ImageEnhance.Brightness(ela_img).enhance(scale)
            
            # Calculate mean ELA value
            ela_array = np.array(ela_img)
            mean_ela = np.mean(ela_array)
            
            os.remove(temp_path)
            
            # AI images often have unusually uniform or low ELA values
            if mean_ela < 10:
                return 0.85, f"Low ELA score ({mean_ela:.2f}). Uniform compression indicates AI generation."
            elif mean_ela > 50:
                return 0.2, f"High ELA score ({mean_ela:.2f}). Natural compression artifacts detected."
            else:
                return 0.5, f"Medium ELA score ({mean_ela:.2f})."
        except Exception as e:
            if os.path.exists("temp_ela.jpg"):
                os.remove("temp_ela.jpg")
            return 0.5, f"Error in ELA: {str(e)}"

    def perform_fft(self, image_path):
        """Frequency Domain Analysis (FFT) to detect anomalies in high frequencies."""
        try:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return 0.5, "Could not read image for FFT."
            
            # Compute 2D FFT
            f = np.fft.fft2(img)
            fshift = np.fft.fftshift(f)
            magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1)
            
            # Calculate high-frequency energy ratio
            rows, cols = img.shape
            crow, ccol = rows // 2, cols // 2
            # Mask low frequencies
            mask = np.ones((rows, cols), np.uint8)
            r = 30
            center = [crow, ccol]
            x, y = np.ogrid[:rows, :cols]
            mask_area = (x - center[0]) ** 2 + (y - center[1]) ** 2 <= r*r
            mask[mask_area] = 0
            
            high_freq_magnitude = magnitude_spectrum * mask
            hf_mean = np.mean(high_freq_magnitude[high_freq_magnitude > 0])
            
            if np.isnan(hf_mean):
                hf_mean = 0

            if hf_mean < 80:
                return 0.75, f"Low High-Frequency Energy ({hf_mean:.1f}). Anomalous frequency distribution."
            else:
                return 0.25, f"Normal High-Frequency Energy ({hf_mean:.1f}). Natural textures."
        except Exception as e:
            return 0.5, f"Error in FFT: {str(e)}"

    def analyze(self, image_path):
        if not os.path.exists(image_path):
            return {"error": "File does not exist."}

        # 1. EXIF (15% weight)
        has_exif, exif_msg = self.check_exif(image_path)
        exif_score = 0.1 if has_exif else 0.9
        
        # 2. Noise/Blur (15% weight)
        noise_score, noise_msg = self.check_noise(image_path)
        
        # 3. ELA (20% weight)
        ela_score, ela_msg = self.check_ela(image_path) if hasattr(self, 'check_ela') else self.perform_ela(image_path)
        
        # 4. FFT (20% weight)
        fft_score, fft_msg = self.perform_fft(image_path)
        
        # 5. Neural Inference (30% weight)
        ai_score = self.ai_model.predict(image_path)
        
        # Aggregate Results
        final_probability = (ai_score * 0.30) + (ela_score * 0.20) + (fft_score * 0.20) + (noise_score * 0.15) + (exif_score * 0.15)
        
        is_ai = final_probability > 0.6
        
        return {
            "is_ai": is_ai,
            "probability": final_probability * 100,
            "metrics": {
                "EXIF Analysis": {"msg": exif_msg, "score": exif_score * 100},
                "Noise Variance": {"msg": noise_msg, "score": noise_score * 100},
                "Error Level Analysis": {"msg": ela_msg, "score": ela_score * 100},
                "Frequency Domain": {"msg": fft_msg, "score": fft_score * 100},
                "Neural Inference": {"msg": f"Model confidence score.", "score": ai_score * 100}
            },
            "final_verdict": "AI Generated / Manipulated" if is_ai else "Authentic Photo"
        }
