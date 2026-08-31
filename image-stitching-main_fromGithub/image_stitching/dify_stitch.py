import cv2
import numpy as np
import base64
from typing import List, Dict

class Image:
    def __init__(self, image_data: np.ndarray, size: int | None = None) -> None:
        """
        Image constructor from numpy array.
        Args:
            image_data: numpy array of image (BGR format)
            size: maximum dimension to resize the image to
        """
        self.image = image_data
        if size is not None:
            h, w = self.image.shape[:2]
            if max(w, h) > size:
                if w > h:
                    self.image = cv2.resize(self.image, (size, int(h * size / w)))
                else:
                    self.image = cv2.resize(self.image, (int(w * size / h), size))

        self.keypoints = None
        self.features = None
        self.H: np.ndarray = np.eye(3)
        self.component_id: int = 0
        self.gain: np.ndarray = np.ones(3, dtype=np.float32)

    def compute_features(self) -> None:
        """Compute SIFT features and keypoints."""
        if self.image is None or self.image.dtype != np.uint8:
            raise ValueError("图像为空或格式不正确 (必须是8位无符号图像)")
        descriptor = cv2.SIFT_create()
        keypoints, features = descriptor.detectAndCompute(self.image, None)
        self.keypoints = keypoints
        self.features = features

class PairMatch:
    def __init__(self, image_a: Image, image_b: Image, matches: list) -> None:
        self.image_a = image_a
        self.image_b = image_b
        self.matches = matches
        self.H = None
        self.status = None
        self.overlap = None
        self.area_overlap = None
        self._Iab = None
        self._Iba = None
        self.matchpoints_a = None
        self.matchpoints_b = None

    def compute_homography(self, ransac_reproj_thresh: float = 5, ransac_max_iter: int = 500) -> None:
        self.matchpoints_a = np.float32([self.image_a.keypoints[m.queryIdx].pt for m in self.matches])
        self.matchpoints_b = np.float32([self.image_b.keypoints[m.trainIdx].pt for m in self.matches])

        self.H, self.status = cv2.findHomography(
            self.matchpoints_b,
            self.matchpoints_a,
            cv2.RANSAC,
            ransac_reproj_thresh,
            maxIters=ransac_max_iter,
        )

    def set_overlap(self) -> None:
        if self.H is None:
            self.compute_homography()

        mask_a = np.ones_like(self.image_a.image[:, :, 0], dtype=np.uint8)
        mask_b = cv2.warpPerspective(
            np.ones_like(self.image_b.image[:, :, 0], dtype=np.uint8), self.H, mask_a.shape[::-1]
        )

        self.overlap = mask_a * mask_b
        self.area_overlap = self.overlap.sum()

    def is_valid(self, alpha: float = 8, beta: float = 0.3) -> bool:
        if self.overlap is None:
            self.set_overlap()

        if self.status is None:
            self.compute_homography()

        matches_in_overlap = self.matchpoints_a[
            self.overlap[
                self.matchpoints_a[:, 1].astype(np.int64),
                self.matchpoints_a[:, 0].astype(np.int64),
            ] == 1
        ]

        return self.status.sum() > alpha + beta * matches_in_overlap.shape[0]

    def set_intensities(self) -> None:
        if self.overlap is None:
            self.set_overlap()

        inverse_overlap = cv2.warpPerspective(
            self.overlap, np.linalg.inv(self.H), self.image_b.image.shape[1::-1]
        )

        self._Iab = (
            np.sum(
                self.image_a.image * np.repeat(self.overlap[:, :, np.newaxis], 3, axis=2),
                axis=(0, 1),
            ) / self.overlap.sum()
        )
        self._Iba = (
            np.sum(
                self.image_b.image * np.repeat(inverse_overlap[:, :, np.newaxis], 3, axis=2),
                axis=(0, 1),
            ) / inverse_overlap.sum()
        )

class MultiImageMatches:
    def __init__(self, images: List[Image], ratio: float = 0.75) -> None:
        self.images = images
        self.matches = {i: {} for i in range(len(images))}
        self.ratio = ratio

    def get_matches(self, idx_a: int, idx_b: int) -> list:
        if idx_b not in self.matches[idx_a]:
            matches = self.compute_matches(self.images[idx_a], self.images[idx_b])
            self.matches[idx_a][idx_b] = matches
            self.matches[idx_b][idx_a] = matches

        return self.matches[idx_a][idx_b]

    def get_pair_matches(self, max_images: int = 6) -> List[PairMatch]:
        pair_matches = []
        for i, image_a in enumerate(self.images):
            possible_matches = sorted(
                [(j, img) for j, img in enumerate(self.images) if j != i],
                key=lambda x, ref_idx=i: len(self.get_matches(ref_idx, x[0])),
                reverse=True,
            )[:max_images]
            for j, image_b in possible_matches:
                if j > i:
                    pair_match = PairMatch(image_a, image_b, self.get_matches(i, j))
                    if pair_match.is_valid():
                        pair_matches.append(pair_match)
        return pair_matches

    def compute_matches(self, image_a: Image, image_b: Image) -> list:
        matcher = cv2.DescriptorMatcher_create("BruteForce")
        raw_matches = matcher.knnMatch(image_a.features, image_b.features, 2)
        matches = []

        for m, n in raw_matches:
            if m.distance < n.distance * self.ratio:
                matches.append(m)

        return matches

# 辅助函数

def find_connected_components(pair_matches: List[PairMatch]) -> List[List[Image]]:
    connected_components = []
    pair_matches_to_check = pair_matches.copy()
    component_id = 0
    while pair_matches_to_check:
        pair_match = pair_matches_to_check.pop(0)
        connected_component = {pair_match.image_a, pair_match.image_b}
        size = len(connected_component)
        stable = False
        while not stable:
            i = 0
            while i < len(pair_matches_to_check):
                pm = pair_matches_to_check[i]
                if pm.image_a in connected_component or pm.image_b in connected_component:
                    connected_component.add(pm.image_a)
                    connected_component.add(pm.image_b)
                    pair_matches_to_check.pop(i)
                else:
                    i += 1
            stable = size == len(connected_component)
            size = len(connected_component)
        connected_components.append(list(connected_component))
        for image in connected_component:
            image.component_id = component_id
        component_id += 1
    return connected_components

def build_homographies(
    connected_components: List[List[Image]], pair_matches: List[PairMatch]
) -> None:
    for connected_component in connected_components:
        component_matches = [
            pm for pm in pair_matches if pm.image_a in connected_component
        ]

        if not component_matches:
            continue

        images_added = set()
        pair_match = component_matches[0]
        pair_match.compute_homography()

        # 设置参考图像
        pair_match.image_a.H = np.eye(3)
        pair_match.image_b.H = pair_match.H
        images_added.add(pair_match.image_a)
        images_added.add(pair_match.image_b)

        while len(images_added) < len(connected_component):
            for pm in component_matches:
                if pm.image_a in images_added and pm.image_b not in images_added:
                    pm.compute_homography()
                    pm.image_b.H = pm.image_a.H @ pm.H
                    images_added.add(pm.image_b)
                    break
                if pm.image_a not in images_added and pm.image_b in images_added:
                    pm.compute_homography()
                    pm.image_a.H = pm.image_b.H @ np.linalg.inv(pm.H)
                    images_added.add(pm.image_a)
                    break

def set_gain_compensations(
    images: List[Image], pair_matches: List[PairMatch], sigma_n: float = 10.0, sigma_g: float = 0.1
) -> None:
    coefficients = []
    results = []

    for k, image in enumerate(images):
        coefs = [np.zeros(3) for _ in range(len(images))]
        result = np.zeros(3)

        for pm in pair_matches:
            if pm.image_a == image:
                pm.set_overlap()
                pm.set_intensities()
                coefs[k] += pm.area_overlap * ((2 * pm._Iab ** 2 / sigma_n ** 2) + (1 / sigma_g ** 2))
                i = images.index(pm.image_b)
                coefs[i] -= (2 / sigma_n ** 2) * pm.area_overlap * pm._Iab * pm._Iba
                result += pm.area_overlap / sigma_g ** 2
            elif pm.image_b == image:
                pm.set_overlap()
                pm.set_intensities()
                coefs[k] += pm.area_overlap * ((2 * pm._Iba ** 2 / sigma_n ** 2) + (1 / sigma_g ** 2))
                i = images.index(pm.image_a)
                coefs[i] -= (2 / sigma_n ** 2) * pm.area_overlap * pm._Iab * pm._Iba
                result += pm.area_overlap / sigma_g ** 2

        coefficients.append(coefs)
        results.append(result)

    coefficients = np.array(coefficients)
    results = np.array(results)
    gains = np.zeros_like(results)

    for channel in range(3):
        coefs = coefficients[:, :, channel]
        res = results[:, channel]
        gains[:, channel] = np.linalg.solve(coefs, res)

    max_pixel_value = max([image.image.max() for image in images])
    if gains.max() * max_pixel_value > 255:
        gains = gains / (gains.max() * max_pixel_value) * 255

    for i, image in enumerate(images):
        image.gain = gains[i]

def single_weights_matrix(shape: tuple) -> np.ndarray:
    h, w = shape[:2]
    x = np.linspace(-1, 1, w)
    y = np.linspace(-1, 1, h)
    xx, yy = np.meshgrid(x, y)
    weights = np.exp(-((xx**2 + yy**2) / 0.5))
    return weights

def get_new_parameters(panorama: np.ndarray, image: np.ndarray, H: np.ndarray) -> tuple:
    h, w = image.shape[:2]
    corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]]).T
    transformed_corners = H @ corners
    transformed_corners = transformed_corners[:2] / transformed_corners[2:3]

    min_x, min_y = transformed_corners.min(axis=1)
    max_x, max_y = transformed_corners.max(axis=1)

    if panorama is not None:
        p_h, p_w = panorama.shape[:2]
        min_x = min(min_x, 0)
        min_y = min(min_y, 0)
        max_x = max(max_x, p_w)
        max_y = max(max_y, p_h)

    new_w = int(np.ceil(max_x - min_x))
    new_h = int(np.ceil(max_y - min_y))
    offset = np.array([[1, 0, -min_x], [0, 1, -min_y], [0, 0, 1]])

    return (new_w, new_h), offset

def simple_blending(images: List[Image]) -> np.ndarray:
    panorama = None
    weights = None
    offset = np.eye(3)
    for image in images:
        H = offset @ image.H
        size, added_offset = get_new_parameters(panorama, image.image, H)
        new_image = cv2.warpPerspective(image.image, added_offset @ H, size)

        if panorama is None:
            panorama = np.zeros_like(new_image)
            weights = np.zeros_like(new_image)
        else:
            panorama = cv2.warpPerspective(panorama, added_offset, size)
            weights = cv2.warpPerspective(weights, added_offset, size)

        image_weights = single_weights_matrix(image.image.shape)
        image_weights = np.repeat(
            cv2.warpPerspective(image_weights, added_offset @ H, size)[:, :, np.newaxis], 3, axis=2
        )

        combined_weights = weights + image_weights
        normalized_weights = np.divide(weights, combined_weights, where=combined_weights != 0)

        panorama = np.where(
            np.logical_and(panorama == 0, new_image == 0),
            0,
            new_image * (1 - normalized_weights) + panorama * normalized_weights
        ).astype(np.uint8)

        weights = combined_weights / (combined_weights.max() if combined_weights.max() > 0 else 1)
        offset = added_offset @ offset

    return panorama

def main(cam1: List[bytes], cam2: List[bytes], cam3: List[bytes]) -> Dict[str, str]:
    """
    Dify工作流图像拼接函数
    Args:
        cam1: 第一张图像的字节数据列表
        cam2: 第二张图像的字节数据列表
        cam3: 第三张图像的字节数据列表
    Returns:
        包含拼接结果的字典，result为base64编码的JPG图像
    """
    try:
        # 解码输入图像
        def decode_image(byte_data: List[bytes]) -> np.ndarray:
            nparr = np.frombuffer(byte_data[0], np.uint8)
            return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        images_data = [decode_image(cam1), decode_image(cam2), decode_image(cam3)]
        images = [Image(img_data, size=800) for img_data in images_data]

        # 计算特征
        for img in images:
            img.compute_features()

        # 图像匹配
        matcher = MultiImageMatches(images)
        pair_matches = matcher.get_pair_matches()
        pair_matches.sort(key=lambda x: len(x.matches), reverse=True)

        # 查找连接组件
        connected_components = find_connected_components(pair_matches)

        # 构建单应矩阵
        build_homographies(connected_components, pair_matches)

        # 计算增益补偿
        for component in connected_components:
            component_matches = [pm for pm in pair_matches if pm.image_a in component]
            set_gain_compensations(component, component_matches)

        # 应用增益补偿
        for img in images:
            img.image = (img.image * img.gain[np.newaxis, np.newaxis, :]).astype(np.uint8)

        # 图像拼接
        results = [simple_blending(component) for component in connected_components]
        stitched_image = results[0] if results else np.zeros((100, 100, 3), dtype=np.uint8)

        # 编码结果为base64
        _, buffer = cv2.imencode('.jpg', stitched_image)
        base64_image = base64.b64encode(buffer).decode('utf-8')

        return {"result": base64_image}
    except Exception as e:
        return {"error": str(e), "result": ""}