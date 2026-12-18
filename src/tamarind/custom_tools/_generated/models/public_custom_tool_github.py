from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..models.public_custom_tool_github_state_type_0 import PublicCustomToolGithubStateType0

T = TypeVar("T", bound="PublicCustomToolGithub")


@_attrs_define
class PublicCustomToolGithub:
    """
    Attributes:
        auto_publish (bool): Whether a push to the linked branch also publishes the new version. False when hidden.
        available (bool): Whether this deployment can connect custom tools to GitHub (the GitHub App is configured).
        branch (None | str): The linked branch. Null when unlinked or hidden.
        commit (None | str): The commit the tool's source was last taken from. Null when unlinked, not yet taken, or
            hidden.
        error (None | str): Why the last connection attempt failed. Null otherwise.
        repo (None | str): The linked GitHub repository as `owner/name`. Null when unlinked or hidden.
        state (None | PublicCustomToolGithubStateType0): Connection state of the link. Null when unlinked or hidden.
    """

    auto_publish: bool
    available: bool
    branch: None | str
    commit: None | str
    error: None | str
    repo: None | str
    state: None | PublicCustomToolGithubStateType0

    def to_dict(self) -> dict[str, Any]:
        auto_publish = self.auto_publish

        available = self.available

        branch: None | str
        branch = self.branch

        commit: None | str
        commit = self.commit

        error: None | str
        error = self.error

        repo: None | str
        repo = self.repo

        state: None | str
        if isinstance(self.state, PublicCustomToolGithubStateType0):
            state = self.state.value
        else:
            state = self.state

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "autoPublish": auto_publish,
                "available": available,
                "branch": branch,
                "commit": commit,
                "error": error,
                "repo": repo,
                "state": state,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        auto_publish = d.pop("autoPublish")

        available = d.pop("available")

        def _parse_branch(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        branch = _parse_branch(d.pop("branch"))

        def _parse_commit(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        commit = _parse_commit(d.pop("commit"))

        def _parse_error(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        error = _parse_error(d.pop("error"))

        def _parse_repo(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        repo = _parse_repo(d.pop("repo"))

        def _parse_state(data: object) -> None | PublicCustomToolGithubStateType0:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                state_type_0 = PublicCustomToolGithubStateType0(data)

                return state_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PublicCustomToolGithubStateType0, data)

        state = _parse_state(d.pop("state"))

        public_custom_tool_github = cls(
            auto_publish=auto_publish,
            available=available,
            branch=branch,
            commit=commit,
            error=error,
            repo=repo,
            state=state,
        )

        return public_custom_tool_github
