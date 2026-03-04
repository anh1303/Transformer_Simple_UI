import os
import mimetypes
import requests
import cloudinary
import cloudinary.uploader
import cloudinary.utils

from cloudinary_config import CloudinaryConfig


class CloudinaryHandler:
    MAX_FILE_SIZE_MB = 50  # Giới hạn upload (có thể chỉnh)

    def __init__(self):
        config = CloudinaryConfig()
        cloudinary.config(
            cloud_name=config.cloud_name,
            api_key=config.api_key,
            api_secret=config.api_secret,
            secure=True
        )

    # --------------------------------------------------
    # PRIVATE: Xác định loại resource
    # --------------------------------------------------
    def _get_file_info(self, file_path: str):
        mime_type, _ = mimetypes.guess_type(file_path)
        file_name = os.path.basename(file_path)

        if mime_type:
            if mime_type.startswith("image"):
                return "image", file_name
            elif mime_type.startswith("video"):
                return "video", file_name

        return "raw", file_name

    # --------------------------------------------------
    # Upload file
    # --------------------------------------------------
    def upload_file(self, file_path: str, folder: str = "Transformer"):
        if not os.path.exists(file_path):
            return {"status": "error", "message": "File path không tồn tại"}

        # Kiểm tra kích thước file
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if file_size_mb > self.MAX_FILE_SIZE_MB:
            return {
                "status": "error",
                "message": f"File vượt quá {self.MAX_FILE_SIZE_MB}MB"
            }

        resource_type, original_name = self._get_file_info(file_path)

        try:
            response = cloudinary.uploader.upload(
                file_path,
                folder=folder,
                resource_type=resource_type,
                use_filename=True,
                unique_filename=True
            )

            return {
                "status": "success",
                "url": response.get("secure_url"),
                "public_id": response.get("public_id"),
                "resource_type": resource_type
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}

    # --------------------------------------------------
    # Tạo link download
    # --------------------------------------------------
    def generate_download_url(self, public_id: str, resource_type: str = "raw"):
        try:
            url, _ = cloudinary.utils.cloudinary_url(
                public_id,
                resource_type=resource_type,
                flags="attachment",
                secure=True
            )
            return url
        except Exception as e:
            return None

    # --------------------------------------------------
    # Download file về local
    # --------------------------------------------------
    def download_to_local(self, public_id: str, save_path: str, resource_type: str = "raw"):
        url = self.generate_download_url(public_id, resource_type)

        if not url:
            return {"status": "error", "message": "Không tạo được URL download"}

        try:
            response = requests.get(url, stream=True, timeout=30)

            if response.status_code != 200:
                return {
                    "status": "error",
                    "message": f"HTTP {response.status_code}"
                }

            with open(save_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            return {"status": "success", "local_path": save_path}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    # --------------------------------------------------
    # Xóa file
    # --------------------------------------------------
    def delete_file(self, public_id: str, resource_type: str):
        try:
            result = cloudinary.uploader.destroy(
                public_id,
                resource_type=resource_type
            )

            if result.get("result") == "ok":
                return {"status": "success", "message": f"Đã xóa {public_id}"}

            return {"status": "fail", "message": result.get("result")}

        except Exception as e:
            return {"status": "error", "message": str(e)}


# --------------------------------------------------
# TEST
# --------------------------------------------------
if __name__ == "__main__":
    handler = CloudinaryHandler()

    # Upload thử
    # result = handler.upload_file("test.txt")
    # print(result)

    # # Nếu upload thành công
    # if result["status"] == "success":
    #     public_id = result["public_id"]

    #     # Tạo link download
    #     print("Download URL:", handler.generate_download_url(public_id))

    #     # Download về local
    #     print(handler.download_to_local(public_id, "downloaded_test.txt", "raw"))

    # Xóa file
    print(handler.delete_file("Transformer/test_e5vk7z.txt", "raw"))