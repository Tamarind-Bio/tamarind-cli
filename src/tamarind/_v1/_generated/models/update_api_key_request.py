from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from dateutil.parser import isoparse

from ..models.api_key_access import ApiKeyAccess
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.api_key_budget import ApiKeyBudget
    from ..models.api_key_permissions import ApiKeyPermissions


T = TypeVar("T", bound="UpdateApiKeyRequest")


@_attrs_define
class UpdateApiKeyRequest:
    """
    Attributes:
        access (ApiKeyAccess | Unset):
        budget (ApiKeyBudget | None | Unset): Not supported yet. Null or absent; a value is 422 `not_supported`.
        expires_at (datetime.datetime | None | Unset): Not supported yet. Null or absent; a value is 422
            `not_supported`.
        name (None | str | Unset): The new name. Control characters are removed and the ends trimmed; nothing left is
            422 `invalid_format`. Absent or null renames nothing.
        org_admin (bool | Unset): Whether to save the Organization admin choice, which needs a verified organization
            admin, is not yet applied and may only change from true to false in this PATCH; accepted only when fine-grained
            keys are on for the account, otherwise refused as an unknown field, as today.
        permissions (ApiKeyPermissions | Unset): Saved per-area permissions, not yet applied when the key is used; Write
            or Run adds Read; duplicates are ignored.
    """

    access: ApiKeyAccess | Unset = UNSET
    budget: ApiKeyBudget | None | Unset = UNSET
    expires_at: datetime.datetime | None | Unset = UNSET
    name: None | str | Unset = UNSET
    org_admin: bool | Unset = UNSET
    permissions: ApiKeyPermissions | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.api_key_budget import ApiKeyBudget

        access: str | Unset = UNSET
        if not isinstance(self.access, Unset):
            access = self.access.value

        budget: dict[str, Any] | None | Unset
        if isinstance(self.budget, Unset):
            budget = UNSET
        elif isinstance(self.budget, ApiKeyBudget):
            budget = self.budget.to_dict()
        else:
            budget = self.budget

        expires_at: None | str | Unset
        if isinstance(self.expires_at, Unset):
            expires_at = UNSET
        elif isinstance(self.expires_at, datetime.datetime):
            expires_at = self.expires_at.isoformat()
        else:
            expires_at = self.expires_at

        name: None | str | Unset
        if isinstance(self.name, Unset):
            name = UNSET
        else:
            name = self.name

        org_admin = self.org_admin

        permissions: dict[str, Any] | Unset = UNSET
        if not isinstance(self.permissions, Unset):
            permissions = self.permissions.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if access is not UNSET:
            field_dict["access"] = access
        if budget is not UNSET:
            field_dict["budget"] = budget
        if expires_at is not UNSET:
            field_dict["expiresAt"] = expires_at
        if name is not UNSET:
            field_dict["name"] = name
        if org_admin is not UNSET:
            field_dict["orgAdmin"] = org_admin
        if permissions is not UNSET:
            field_dict["permissions"] = permissions

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.api_key_budget import ApiKeyBudget
        from ..models.api_key_permissions import ApiKeyPermissions

        d = dict(src_dict)
        _access = d.pop("access", UNSET)
        access: ApiKeyAccess | Unset
        if isinstance(_access, Unset):
            access = UNSET
        else:
            access = ApiKeyAccess(_access)

        def _parse_budget(data: object) -> ApiKeyBudget | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                budget_type_0 = ApiKeyBudget.from_dict(data)

                return budget_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(ApiKeyBudget | None | Unset, data)

        budget = _parse_budget(d.pop("budget", UNSET))

        def _parse_expires_at(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_at_type_0 = isoparse(data)

                return expires_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        expires_at = _parse_expires_at(d.pop("expiresAt", UNSET))

        def _parse_name(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        name = _parse_name(d.pop("name", UNSET))

        org_admin = d.pop("orgAdmin", UNSET)

        _permissions = d.pop("permissions", UNSET)
        permissions: ApiKeyPermissions | Unset
        if isinstance(_permissions, Unset):
            permissions = UNSET
        else:
            permissions = ApiKeyPermissions.from_dict(_permissions)

        update_api_key_request = cls(
            access=access,
            budget=budget,
            expires_at=expires_at,
            name=name,
            org_admin=org_admin,
            permissions=permissions,
        )

        return update_api_key_request
