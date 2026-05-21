"""CLEARPATH CDP — Image Preprocessor for OCR."""
import cv2
import numpy as np


class ImagePreprocessor:
    """Preprocessing citra untuk meningkatkan akurasi Tesseract OCR."""

    def deskew(self, image: np.ndarray) -> np.ndarray:
        """Hitung sudut kemiringan dan rotasi otomatis dokumen miring."""
        coords = np.column_stack(np.where(image > 0))
        if len(coords) == 0:
            return image
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
            
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return rotated

    def denoise(self, image: np.ndarray) -> np.ndarray:
        """cv2.fastNlMeansDenoising untuk dokumen dengan noise."""
        return cv2.fastNlMeansDenoising(image, None, 10, 7, 21)

    def binarize(self, image: np.ndarray) -> np.ndarray:
        """cv2.adaptiveThreshold GAUSSIAN_C untuk dokumen heterogen."""
        # Check if already grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        # Adaptive thresholding
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        return binary

    def enhance_resolution(self, image: np.ndarray, target_dpi: int = 300) -> np.ndarray:
        """Upscale gambar menggunakan LANCZOS interpolation."""
        # Simple upscale heuristic (x2) if image is too small
        (h, w) = image.shape[:2]
        if h < 2000 or w < 1500:
            return cv2.resize(image, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_LANCZOS4)
        return image

    def remove_borders(self, image: np.ndarray) -> np.ndarray:
        """Deteksi dan crop area teks menggunakan contour detection."""
        # Skip for now to prevent cropping actual table borders
        return image

    def preprocess_pipeline(self, image_path: str) -> np.ndarray:
        """
        Jalankan semua langkah di atas secara berurutan.
        
        Args:
            image_path: Path to the image file.
            
        Returns:
            np.ndarray: Gambar biner siap OCR
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")

        image = self.enhance_resolution(image)
        gray = self.binarize(image)
        denoised = self.denoise(gray)
        # Note: Invert before deskew if needed, depending on thresholding logic
        # For adaptiveThreshold, background is usually white (255)
        # deskew expects white text on black background for minAreaRect
        inverted = cv2.bitwise_not(denoised)
        deskewed_inverted = self.deskew(inverted)
        final_image = cv2.bitwise_not(deskewed_inverted)
        
        return final_image
