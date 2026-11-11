# SPDX-FileCopyrightText: 2026 R28 AI, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Shared request pieces for the Linear pack.

Three things recur across every domain in Linear's API, so they are declared
once here rather than repeated on forty schemas:

**The comparators.** Linear filters are built from a comparator object per
field — ``{"title": {"containsIgnoreCase": "flake"}}`` — and the same handful of
comparator types are reused for every string, id, number, date and boolean in
the schema. They are modelled in full: a comparator missing an operator the API
accepts rejects a filter the model was right to write, and the model cannot tell
that from Linear refusing it.

**The Relay page arguments.** Every connection in Linear takes the same
``first``/``after`` pair. See :data:`~charter.packs.linear.LINEAR_PAGINATION`
for the cursor that reads them back.

**The priority scale.** An integer on the wire, and meaningless without the
mapping Linear documents for it.

API Reference: https://linear.app/developers/filtering
"""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, Union

from pydantic import Field

from charter.types.model import PackModel, resolve_forward_refs

__all__ = [
    "StringComparator",
    "ContentComparator",
    "RelationExistsComparator",
    "EstimateComparator",
    "SlaStatusComparator",
    "CyclePeriodComparator",
    "TeamVisibilityComparator",
    "Day",
    "FrequencyResolutionType",
    "InitiativeTab",
    "ProjectTab",
    "PipelineTab",
    "TeamVisibility",
    "SlaStatus",
    "CyclePeriod",
    "DurationComparator",
    "NullableStringComparator",
    "StringArrayComparator",
    "IdComparator",
    "NumberComparator",
    "NullableNumberComparator",
    "DateComparator",
    "NullableDateComparator",
    "BooleanComparator",
    "PageVariables",
    "Priority",
    "PRIORITY_DESCRIPTION",
    "PaginationOrderBy",
    "SlaDayCountType",
    "ReleasePipelineType",
    "ReleaseStageType",
    "NullableTimelessDateComparator",
    "SubTypeComparator",
    "WorkflowDefinitionIdComparator",
    "SourceMetadataComparator",
    "ReleasePipelineTypeComparator",
    "ReleaseStageTypeComparator",
    "JSONObject",
]


# Linear's priority scale, which is an integer on the wire and meaningless
# without this mapping. The wording is Linear's own: the SDL documents 3 as
# "Medium", not "Normal".
# https://linear.app/developers/filtering
Priority = Literal[0, 1, 2, 3, 4]
PRIORITY_DESCRIPTION = (
    "The priority of the issue. 0 = No priority, 1 = Urgent, 2 = High, 3 = Medium, 4 = Low."
)

PaginationOrderBy = Literal["createdAt", "updatedAt"]
"""Which timestamp a connection is ordered by. Linear orders by ``updatedAt``
when the argument is absent."""

SlaDayCountType = Literal["all", "onlyBusinessDays"]
"""Whether an SLA counts calendar days or business days only."""

Day = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
"""A day of the week, capitalised the way Linear's enum spells it."""

FrequencyResolutionType = Literal["daily", "weekly"]
"""The unit an update-reminder frequency is counted in."""

InitiativeTab = Literal["overview", "projects", "updates"]
"""Which tab of an initiative a favorite points at."""

ProjectTab = Literal["customers", "documents", "issues", "loops", "updates"]
"""Which tab of a project a favorite points at."""

PipelineTab = Literal["releaseNotes", "releases"]
"""Which tab of a release pipeline a favorite points at."""

TeamVisibility = Literal["public", "private", "restricted"]
"""Who can see a team."""

SlaStatus = Literal["Breached", "Completed", "Failed", "HighRisk", "LowRisk", "MediumRisk"]
"""Where an issue stands against its SLA."""

CyclePeriod = Literal["after", "before", "during"]
"""When, relative to a cycle, something happened — for example when an issue
was added to one."""

ReleasePipelineType = Literal["continuous", "scheduled"]
"""How a release pipeline produces releases."""

ReleaseStageType = Literal["canceled", "completed", "planned", "started"]
"""Where a release sits in its pipeline."""

# Linear's JSONObject scalar: string and number values, as attachment metadata
# and similar free-form maps use.
JSONObject = Dict[str, Union[str, int, float]]


class StringComparator(PackModel):
    """String comparators for a Linear filter.

    Comparators on the same object combine with AND. Every operator Linear's
    ``StringComparator`` accepts is here: a closed subset would reject filters
    the API would have honoured.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[str] = Field(None, description="Equals constraint.")
    neq: Optional[str] = Field(None, description="Does not equal the given value.")
    eq_ignore_case: Optional[str] = Field(
        None,
        description=(
            "Equals case insensitive. Matches any values that matches the given "
            "string case insensitive."
        ),
    )
    neq_ignore_case: Optional[str] = Field(
        None,
        description=(
            "Not-equals case insensitive. Matches any values that don't match the "
            "given string case insensitive."
        ),
    )
    # `in` is a Python keyword. The trailing underscore is stripped by the
    # camel-case conversion on the way to the wire, so this arrives as `in`
    # without needing a Pydantic alias — which would collide with the alias
    # machinery the LLM view installs.
    in_: Optional[List[str]] = Field(None, description="In-array constraint.")
    nin: Optional[List[str]] = Field(None, description="Not-in-array constraint.")
    contains: Optional[str] = Field(
        None,
        description="Contains constraint. Matches any values that contain the given string.",
    )
    contains_ignore_case: Optional[str] = Field(
        None,
        description=(
            "Contains case insensitive constraint. Matches any values that contain "
            "the given string case insensitive."
        ),
    )
    contains_ignore_case_and_accent: Optional[str] = Field(
        None,
        description=(
            "Contains case and accent insensitive constraint. Matches any values "
            "that contain the given string case and accent insensitive."
        ),
    )
    not_contains: Optional[str] = Field(
        None,
        description=(
            "Doesn't contain constraint. Matches any values that don't contain the given string."
        ),
    )
    not_contains_ignore_case: Optional[str] = Field(
        None,
        description=(
            "Doesn't contain case insensitive constraint. Matches any values that "
            "don't contain the given string case insensitive."
        ),
    )
    starts_with: Optional[str] = Field(
        None,
        description=(
            "Starts with constraint. Matches any values that start with the given string."
        ),
    )
    starts_with_ignore_case: Optional[str] = Field(
        None,
        description=(
            "Starts with case insensitive constraint. Matches any values that start"
            " with the given string."
        ),
    )
    not_starts_with: Optional[str] = Field(
        None,
        description=(
            "Doesn't start with constraint. Matches any values that don't start "
            "with the given string."
        ),
    )
    ends_with: Optional[str] = Field(
        None,
        description=("Ends with constraint. Matches any values that end with the given string."),
    )
    not_ends_with: Optional[str] = Field(
        None,
        description=(
            "Doesn't end with constraint. Matches any values that don't end with the given string."
        ),
    )


class NullableStringComparator(StringComparator):
    """A string comparator for a field that may be null.

    API Reference: https://linear.app/developers/filtering
    """

    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class IdComparator(PackModel):
    """UUID comparators for a Linear filter.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[str] = Field(None, description="Equals constraint.")
    neq: Optional[str] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[str]] = Field(None, description="In-array constraint.")
    nin: Optional[List[str]] = Field(None, description="Not-in-array constraint.")


class NumberComparator(PackModel):
    """Numeric comparators for a Linear filter.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[float] = Field(None, description="Equals the given value.")
    neq: Optional[float] = Field(None, description="Does not equal the given value.")
    lt: Optional[float] = Field(
        None,
        description=(
            "Less-than constraint. Matches any values that are less than the given value."
        ),
    )
    lte: Optional[float] = Field(
        None,
        description=(
            "Less-than-or-equal constraint. Matches any values that are less than "
            "or equal to the given value."
        ),
    )
    gt: Optional[float] = Field(
        None,
        description=(
            "Greater-than constraint. Matches any values that are greater than the given value."
        ),
    )
    gte: Optional[float] = Field(
        None,
        description=(
            "Greater-than-or-equal constraint. Matches any values that are greater "
            "than or equal to the given value."
        ),
    )
    in_: Optional[List[float]] = Field(None, description="In-array constraint.")
    nin: Optional[List[float]] = Field(None, description="Not-in-array constraint.")


class NullableNumberComparator(NumberComparator):
    """A numeric comparator for a field that may be null."""

    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class StringArrayComparator(PackModel):
    """Comparators for a list of strings, such as a customer's ``domains``.

    Each item is matched with the operators of a :class:`StringComparator`.

    API Reference: https://linear.app/developers/filtering
    """

    some: Optional[StringComparator] = Field(
        None, description="Compound filters, one of which needs to be matched."
    )
    every: Optional[StringComparator] = Field(
        None, description="Compound filters, all of which need to be matched."
    )
    length: Optional[NumberComparator] = Field(
        None, description="Length of the array. Matches any values that have the given length."
    )


class DateComparator(PackModel):
    """Date comparators for a Linear filter.

    Values are ISO 8601 timestamps, such as ``2026-09-13T00:00:00.000Z``.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[str] = Field(None, description="Equals constraint.")
    neq: Optional[str] = Field(None, description="Not-equals constraint.")
    lt: Optional[str] = Field(
        None,
        description=(
            "Less-than constraint. Matches any values that are less than the given value."
        ),
    )
    lte: Optional[str] = Field(
        None,
        description=(
            "Less-than-or-equal constraint. Matches any values that are less than "
            "or equal to the given value."
        ),
    )
    gt: Optional[str] = Field(
        None,
        description=(
            "Greater-than constraint. Matches any values that are greater than the given value."
        ),
    )
    gte: Optional[str] = Field(
        None,
        description=(
            "Greater-than-or-equal constraint. Matches any values that are greater "
            "than or equal to the given value."
        ),
    )
    in_: Optional[List[str]] = Field(None, description="In-array constraint.")
    nin: Optional[List[str]] = Field(None, description="Not-in-array constraint.")


class NullableDateComparator(DateComparator):
    """A date comparator for a field that may be null."""

    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class BooleanComparator(PackModel):
    """Boolean comparators for a Linear filter.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[bool] = Field(None, description="Equals the given value.")
    neq: Optional[bool] = Field(None, description="Does not equal the given value.")


class PageVariables(PackModel):
    """The Relay pagination arguments every Linear connection accepts.

    API Reference: https://linear.app/developers/pagination
    """

    first: Optional[int] = Field(
        default=50,
        ge=1,
        le=250,
        description=("The number of items to forward paginate (used with after). Defaults to 50."),
    )
    after: Optional[str] = Field(
        default=None,
        description="A cursor to be used with first for forward pagination",
    )


class ContentComparator(PackModel):
    """Substring comparators for a searchable-content field.

    Narrower than :class:`StringComparator`: Linear only offers containment
    here.

    API Reference: https://linear.app/developers/filtering
    """

    contains: Optional[str] = Field(None, description="[Internal] Contains constraint.")
    not_contains: Optional[str] = Field(None, description="[Internal] Not-contains constraint.")


class RelationExistsComparator(PackModel):
    """Whether a relationship exists at all.

    Used for the ``has*Relations`` filters — "is this issue blocked by
    anything?" rather than "which issue blocks it".

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[bool] = Field(None, description="Equals constraint.")
    neq: Optional[bool] = Field(None, description="Not equals constraint.")


class EstimateComparator(PackModel):
    """Comparators for an issue estimate.

    A numeric comparator that also composes: ``and_``/``or_`` take lists of
    plain numeric comparators.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[float] = Field(None, description="Equals the given value.")
    neq: Optional[float] = Field(None, description="Does not equal the given value.")
    lt: Optional[float] = Field(
        None,
        description=(
            "Less-than constraint. Matches any values that are less than the given value."
        ),
    )
    lte: Optional[float] = Field(
        None,
        description=(
            "Less-than-or-equal constraint. Matches any values that are less than "
            "or equal to the given value."
        ),
    )
    gt: Optional[float] = Field(
        None,
        description=(
            "Greater-than constraint. Matches any values that are greater than the given value."
        ),
    )
    gte: Optional[float] = Field(
        None,
        description=(
            "Greater-than-or-equal constraint. Matches any values that are greater "
            "than or equal to the given value."
        ),
    )
    in_: Optional[List[float]] = Field(None, description="In-array constraint.")
    nin: Optional[List[float]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )
    and_: Optional[List[NullableNumberComparator]] = Field(
        None, description="Compound filters, one of which need to be matched by the estimate."
    )
    or_: Optional[List[NullableNumberComparator]] = Field(
        None, description="Compound filters, all of which need to be matched by the estimate."
    )


class SlaStatusComparator(PackModel):
    """Comparators for an issue's SLA status.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[SlaStatus] = Field(None, description="Equals constraint.")
    neq: Optional[SlaStatus] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[SlaStatus]] = Field(None, description="In-array constraint.")
    nin: Optional[List[SlaStatus]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class CyclePeriodComparator(PackModel):
    """Comparators for which cycle period something falls in.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[CyclePeriod] = Field(None, description="Equals constraint.")
    neq: Optional[CyclePeriod] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[CyclePeriod]] = Field(None, description="In-array constraint.")
    nin: Optional[List[CyclePeriod]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class TeamVisibilityComparator(PackModel):
    """Comparators for a team's visibility.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[TeamVisibility] = Field(None, description="Equals constraint.")
    neq: Optional[TeamVisibility] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[TeamVisibility]] = Field(None, description="In-array constraint.")
    nin: Optional[List[TeamVisibility]] = Field(None, description="Not-in-array constraint.")


class NullableTimelessDateComparator(NullableDateComparator):
    """Comparators for a calendar date that may be null.

    Values are ``YYYY-MM-DD`` or a duration such as ``-P2D``. Linear types
    this separately from :class:`NullableDateComparator` (timestamps); the
    operators are the same.

    API Reference: https://linear.app/developers/filtering
    """


class SubTypeComparator(PackModel):
    """Comparators for a source subtype string that may be null.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[str] = Field(None, description="Equals the given value.")
    neq: Optional[str] = Field(None, description="Does not equal the given value.")
    in_: Optional[List[str]] = Field(None, description="In-array constraint.")
    nin: Optional[List[str]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class WorkflowDefinitionIdComparator(PackModel):
    """Comparators for the workflow definition that created an issue.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[str] = Field(None, description="Equals constraint.")
    neq: Optional[str] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[str]] = Field(None, description="In-array constraint.")
    nin: Optional[List[str]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class SourceMetadataComparator(PackModel):
    """Comparators for how an issue was created — an integration, intake, or not.

    Salesforce-specific metadata is marked ``[INTERNAL]`` in Linear's schema
    and is not modelled.

    API Reference: https://linear.app/developers/filtering
    """

    null: Optional[bool] = Field(
        None,
        description=(
            "When true, matches issues without an external source: issues with "
            "no source metadata and issues created through the API, an OAuth "
            "application, or a loop. When false, matches issues created by an "
            "integration or an intake source such as email."
        ),
    )
    sub_type: Optional[SubTypeComparator] = Field(None, description="Comparator for the sub type.")
    workflow_definition_id: Optional[WorkflowDefinitionIdComparator] = Field(
        None, description="Comparator for the workflow definition that created the issue."
    )


class ReleasePipelineTypeComparator(PackModel):
    """Comparators for a release pipeline's type.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[ReleasePipelineType] = Field(None, description="Equals constraint.")
    neq: Optional[ReleasePipelineType] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[ReleasePipelineType]] = Field(None, description="In-array constraint.")
    nin: Optional[List[ReleasePipelineType]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class ReleaseStageTypeComparator(PackModel):
    """Comparators for a release stage's type.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[ReleaseStageType] = Field(None, description="Equals constraint.")
    neq: Optional[ReleaseStageType] = Field(None, description="Not-equals constraint.")
    in_: Optional[List[ReleaseStageType]] = Field(None, description="In-array constraint.")
    nin: Optional[List[ReleaseStageType]] = Field(None, description="Not-in-array constraint.")
    null: Optional[bool] = Field(
        None,
        description=(
            "Null constraint. Matches any non-null values if the given value is "
            "false, otherwise it matches null values."
        ),
    )


class DurationComparator(PackModel):
    """Comparators for a measured duration, in seconds.

    Linear derives these from an issue's history — how long it sat in triage,
    how long it took to lead, how long a cycle ran.

    API Reference: https://linear.app/developers/filtering
    """

    eq: Optional[float] = Field(None, description="Equals the given number of seconds.")
    neq: Optional[float] = Field(None, description="Does not equal the given number of seconds.")
    lt: Optional[float] = Field(None, description="Is shorter than the given duration.")
    lte: Optional[float] = Field(None, description="Is at most the given duration.")
    gt: Optional[float] = Field(None, description="Is longer than the given duration.")
    gte: Optional[float] = Field(None, description="Is at least the given duration.")
    in_: Optional[List[float]] = Field(None, description="Is one of the given durations.")
    nin: Optional[List[float]] = Field(None, description="Is not one of the given durations.")
    null: Optional[bool] = Field(
        None, description="True to match only where the duration is unset."
    )


resolve_forward_refs(EstimateComparator)
