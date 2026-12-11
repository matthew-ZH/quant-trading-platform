from .sma_cross import DESCRIPTION, NAME, generate_signal

STRATEGIES = {NAME: generate_signal}
STRATEGY_META = {
    NAME: {
        "description": DESCRIPTION,
        "params": {"fast": "fast SMA window (default 10)", "slow": "slow SMA window (default 30)"},
    }
}
