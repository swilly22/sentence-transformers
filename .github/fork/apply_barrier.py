fn = "tests/sentence_transformer/test_trainer.py"
s = open(fn).read()
old = """        trainer.train()
        assert not torch.equal(initial_weights, next(model.parameters()))
    finally:
        dist.destroy_process_group()"""
new = """        trainer.train()
        assert not torch.equal(initial_weights, next(model.parameters()))
        # neither rank tears its connections down while the other still uses them
        dist.barrier()
    finally:
        dist.destroy_process_group()"""
assert old in s
open(fn, "w").write(s.replace(old, new))
