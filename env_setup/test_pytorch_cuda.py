"""Simple environment check for PyTorch CUDA availability."""

from __future__ import annotations

import sys


def main() -> int:
    try:
        import torch
    except ImportError:
        print("PyTorch is not installed. Please install torch first.")
        return 1

    print("PyTorch environment check")
    print(f"torch.__version__: {torch.__version__}")
    print(f"torch.version.cuda: {torch.version.cuda}")
    print(f"CUDA available: {torch.cuda.is_available()}")

    if not torch.cuda.is_available():
        print("CUDA is not available. Check your PyTorch build, CUDA toolkit, and GPU driver.")
        return 1

    device_count = torch.cuda.device_count()
    print(f"GPU count: {device_count}")

    for index in range(device_count):
        print(f"GPU {index}: {torch.cuda.get_device_name(index)}")

    if torch.backends.cudnn.is_available():
        print(f"cuDNN available: True (version: {torch.backends.cudnn.version()})")
    else:
        print("cuDNN available: False")

    device = torch.device("cuda:0")
    x = torch.tensor([1.0, 2.0, 3.0], device=device)
    y = torch.tensor([4.0, 5.0, 6.0], device=device)
    z = x + y

    print(f"CUDA tensor result: {z.tolist()}")
    print("PyTorch CUDA environment is working correctly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
