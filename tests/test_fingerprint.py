#!/usr/bin/env python3
"""
机器指纹一致性测试用例

验证多次调用 compute_fingerprint() 生成的指纹是否一致
"""

import sys
import os

# 添加src目录到路径，以便导入verification_core模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from verification_core.fingerprint import compute_fingerprint, get_fingerprint_factors


def test_fingerprint_consistency():
    """测试多次生成的机器指纹是否一致"""
    print("=" * 60)
    print("机器指纹一致性测试")
    print("=" * 60)

    # 生成10次指纹
    fingerprints = []
    test_count = 10

    print(f"\n正在生成 {test_count} 次机器指纹...\n")

    factors = get_fingerprint_factors()
    print("本次使用的指纹因子:")
    for k in sorted(factors.keys()):
        print(f"  - {k}: {factors[k]}")

    for i in range(test_count):
        fp = compute_fingerprint()
        fingerprints.append(fp)
        print(f"第 {i+1:2d} 次生成: {fp}")

    # 验证所有指纹是否一致
    print("\n" + "=" * 60)
    print("验证结果:")
    print("=" * 60)

    first_fp = fingerprints[0]
    all_same = all(fp == first_fp for fp in fingerprints)

    if all_same:
        print(f"✓ 通过: 所有 {test_count} 次生成的指纹完全一致")
        print(f"  指纹值: {first_fp}")
    else:
        print("✗ 失败: 生成的指纹不一致!")
        print("\n不一致的指纹:")
        unique_fps = list(set(fingerprints))
        for i, fp in enumerate(unique_fps, 1):
            count = fingerprints.count(fp)
            print(f"  {i}. {fp} (出现 {count} 次)")

    print("=" * 60)

    return all_same


if __name__ == "__main__":
    success = test_fingerprint_consistency()
    sys.exit(0 if success else 1)
