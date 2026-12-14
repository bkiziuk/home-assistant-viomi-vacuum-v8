"""Helpers for safely parsing Viomi command and property responses."""

import ast


def parse_command_params(params):
    """Parse list parameters rendered as strings by Home Assistant templates."""
    if (
        not isinstance(params, list)
        or len(params) != 1
        or not isinstance(params[0], str)
    ):
        return params

    value = params[0]
    if "[" in value and "]" in value:
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError) as err:
            raise ValueError("Invalid literal command parameters") from err
        if not isinstance(parsed, list):
            raise ValueError("Command parameters must be a list")
        return parsed

    if value.isnumeric():
        return [int(value)]
    return params


def parse_device_properties(values, properties, references):
    """Validate and map a get_prop response to named properties."""
    if not isinstance(values, (list, tuple)) or len(values) != len(properties):
        raise ValueError("Unexpected get_prop response length")

    state = dict(zip(properties, values))
    state.update({key: state[source] for key, source in references.items()})
    return state
