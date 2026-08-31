import cv2
import numpy as np


class Image:
    def __init__(self, path: str, size: int | None = None) -> None:
        """
        Image constructor.

        Args:
            path: path to the image
            size: maximum dimension to resize the image to
        """
        self.path = path
        # Handle Unicode paths on Windows
        with open(path, 'rb') as f:
            data = f.read()
        self.image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if self.image is None:
            raise ValueError(f"无法加载图像: {path}")
        if size is not None:
            h, w = self.image.shape[:2]
            if max(w, h) > size:
                if w > h:
                    new_h = int(h * size / w)
                    self.image = cv2.resize(self.image, (size, new_h))
                else:
                    new_w = int(w * size / h)
                    self.image = cv2.resize(self.image, (new_w, size))
        self.H: np.ndarray = np.eye(3)
        self.component_id: int = 0
        self.gain: np.ndarray = np.ones(3, dtype=np.float32)
        self.keypoints = None
        self.features = None

    @classmethod
    def from_bytes(cls, data: bytes, size: int | None = None) -> 'Image':
        """Create an Image instance from byte data."""
        nparr = np.frombuffer(data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("无法解码图像数据")
        instance = cls.__new__(cls)
        instance.path = None
        instance.image = image
        if size is not None:
            h, w = image.shape[:2]
            if max(w, h) > size:
                if w > h:
                    new_h = int(h * size / w)
                    instance.image = cv2.resize(image, (size, new_h))
                else:
                    new_w = int(w * size / h)
                    instance.image = cv2.resize(image, (new_w, size))
        instance.H = np.eye(3)
        instance.component_id = 0
        instance.gain = np.ones(3, dtype=np.float32)
        instance.keypoints = None
        instance.features = None
        return instance


    def compute_features(self) -> None:
        """Compute the features and the keypoints of the image using SIFT."""
        if self.image is None or self.image.dtype != np.uint8:
            raise ValueError("图像为空或格式不正确 (必须是8位无符号图像)")
        descriptor = cv2.SIFT_create()
        keypoints, features = descriptor.detectAndCompute(self.image, None)
        self.keypoints = keypoints
        self.features = features
