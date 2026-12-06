"""Whole-history predictions for the archived fixed-lower comparisons."""

from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product


@dataclass(frozen=True)
class Frame:
    key: str
    stream: int
    regime: str
    age: int
    names: int
    knots: int
    rows: int
    fraction: Fraction
    bounds: tuple
    cohort: str
    weight: Fraction = Fraction(1)

    def feature(self, name):
        if name == 'names':
            return Fraction(self.names)
        return Fraction(self.knots if name == 'density' else self.rows, self.names)


def weighted(values):
    values = tuple(values)
    return sum(value * weight for value, weight in values) / sum(weight for _, weight in values)


def subtract(a, b):
    return a[0] - b[1], a[1] - b[0]


def scale(a, amount):
    return tuple(sorted((a[0] * amount, a[1] * amount)))


def square(a):
    values = [a[0] ** 2, a[1] ** 2]
    return (0 if a[0] <= 0 <= a[1] else min(values), max(values))


def average_bounds(pairs):
    pairs = tuple(pairs)
    return tuple(float(weighted((bound[i], weight) for bound, weight in pairs)) for i in (0, 1))


def outcome_interval(frame):
    return float(frame.fraction), frame.bounds


def evaluate_loss(target, pred):
    estimate, expected_range = target
    chosen, predicted_range = pred
    return dict(estimate=estimate, estimate_interval=expected_range, prediction=chosen,
                prediction_interval=predicted_range, error_squared=(estimate - chosen) ** 2,
                error_squared_bounds=square(subtract(expected_range, predicted_range)))


def risk(rows, weights):
    groups = defaultdict(list)
    for row, weight in zip(rows, weights, strict=True):
        groups[row['stream']].append((row, weight))
    fold = {}
    for stream, samples in sorted(groups.items()):
        if any('error_squared' not in row for row, _ in samples):
            return {'folds_complete': False, 'predictions': rows}
        estimate = weighted((row['error_squared'], weight) for row, weight in samples)
        limits = average_bounds((row['error_squared_bounds'], weight) for row, weight in samples)
        fold[str(stream)] = {'mean_squared_error': estimate, 'squared_risk_bounds': limits, 'scored_frames': len(samples)}
    return {'folds_complete': True, 'predictions': rows, 'held_out_histories': len(fold), 'per_history': fold,
            'mean_squared_error': weighted((r['mean_squared_error'], 1) for r in fold.values()),
            'squared_risk_bounds': average_bounds((r['squared_risk_bounds'], 1) for r in fold.values())}


def common_change(frames, model, *, constrained=True):
    lookup = {(f.stream, f.names): f for f in frames if f.stream in (0, 2) and f.names in (39, 51) and f.regime == 'native'}
    rows = []
    for target in (0, 2):
        train = 2-target
        old, later = lookup[target, 39], lookup[target, 51]
        fit_old, fit_later = lookup[train, 39], lookup[train, 51]
        observed = (float(later.fraction - old.fraction), subtract(later.bounds, old.bounds))
        row = {'stream': target, 'other_history': train, 'target_cells': (old.key, later.key), 'training_cells': (fit_old.key, fit_later.key)}
        if model == 'zero_change':
            prediction = (0, (0, 0))
        else:
            delta = later.feature(model) - old.feature(model)
            fit_delta = fit_later.feature(model) - fit_old.feature(model)
            row.update(target_predictor_change=str(delta), training_predictor_change=str(fit_delta))
            if not fit_delta:
                rows.append(row | {'unidentified': 'same training feature at both native sizes'})
                continue
            slope = float((fit_later.fraction - fit_old.fraction) / fit_delta)
            slope_range = scale(subtract(fit_later.bounds, fit_old.bounds), 1 / float(fit_delta))
            if constrained:
                clip = min if model == 'names' else max
                slope, slope_range = clip(slope, 0), tuple(clip(t, 0) for t in slope_range)
            prediction = (slope * float(delta), scale(slope_range, float(delta)))
            row.update(training_slope=slope, training_slope_interval=slope_range)
        rows.append(row | evaluate_loss(observed, prediction))
    return risk(rows, (1, 1))


def nearest(frames, model):
    rows = []
    for target in frames:
        fit = tuple(source for source in frames if source.stream != target.stream)
        if model == 'other_history_mean':
            groups = defaultdict(list)
            for member in fit:
                groups[member.stream].append(member)
            mixture = [(member, member.weight / sum(f.weight for f in group)) for group in groups.values() for member in group]
            closest = None
        else:
            separation = [abs(source.feature(model) - target.feature(model)) for source in fit]
            closest = min(separation)
            mixture = [(member, member.weight) for member, apart in zip(fit, separation, strict=True) if apart == closest]
        weight_total = sum(weight for _, weight in mixture)
        point = float(weighted((member.fraction, weight) for member, weight in mixture))
        lo_hi = average_bounds((member.bounds, float(weight)) for member, weight in mixture)
        row = {'stream': target.stream, 'cell': target.key, 'cohort': target.cohort,
               'weight': str(target.weight), 'nearest_feature_separation': None if closest is None else str(closest),
               'training_contributions': [{'cell': member.key, 'stream': member.stream, 'cohort': member.cohort,
                                           'weight': str(weight / weight_total)} for member, weight in mixture]}
        rows.append(row | evaluate_loss(outcome_interval(target), (point, lo_hi)))
    return risk(rows, (f.weight for f in frames))


def compare(frames, aliases):
    split = tuple(replace(frame, weight=Fraction(1, 2)) if frame.key in aliases else frame for frame in frames)
    split += tuple(replace(alias, weight=Fraction(1, 2)) for alias in aliases.values())
    all_support = {}
    models = ('names', 'density', 'retained_density', 'other_history_mean')
    for keep_thinned, keep_small in product((True, False), repeat=2):
        label = f"{'include' if keep_thinned else 'exclude'}_thinned__{'include' if keep_small else 'exclude'}_34"
        for many, scope in ((frames, 'unique_frames'), (split, 'transport_half_weights')):
            specific = tuple(f for f in many if (keep_thinned or f.regime != 'thinned') and (keep_small or f.names != 34))
            all_support[f'{label}__{scope}'] = {model: nearest(specific, model) for model in models}
    matched = {policy: {model: common_change(frames, model, constrained=constraint)
                        for model in ('names', 'density', 'retained_density', 'zero_change')}
               for policy, constraint in (('directional', True), ('unrestricted', False))}
    return {'matched_change': matched, 'nearest_other_history': all_support}
