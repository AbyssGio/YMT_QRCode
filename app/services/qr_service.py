"""二维码生成服务。

将任意文本 (通常是溯源页的绝对 URL) 编码为 PNG 字节流。
不涉及持久化, 由调用方 (视图) 决定如何返回或存储, 便于测试与替换。
"""
import io

import qrcode


class QrService:
    """二维码生成。"""

    @staticmethod
    def render_png(
        data: str,
        box_size: int = 10,
        border: int = 4,
    ) -> bytes:
        """把 data 编码为二维码并返回 PNG 字节。

        :param data: 待编码的文本 (如溯源页绝对 URL)
        :param box_size: 每个二维码点的像素大小
        :param border: 二维码四周留白 (以点为单位)
        """
        qr = qrcode.QRCode(box_size=box_size, border=border)
        qr.add_data(data)
        qr.make(fit=True)
        image = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()
