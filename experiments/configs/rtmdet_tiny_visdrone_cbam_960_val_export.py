_base_ = './rtmdet_tiny_visdrone_cbam_960.py'

test_dataloader = _base_.val_dataloader
test_evaluator = _base_.val_evaluator
