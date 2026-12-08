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


T = TypeVar("T", bound="CreateApiKeyRequest")


@_attrs_define
class CreateApiKeyRequest:
    """
    Attributes:
        name (str): Control characters are removed and the ends trimmed. Nothing left is 422 `invalid_format`.
        service_account_id (str): The service account to make the key for. Without it (absent or null) the request is
            403 `session_required`, checked before the rest of the body, because a key never makes a key for its own owner.
        access (ApiKeyAccess | Unset):
        budget (ApiKeyBudget | None | Unset): Not supported yet. Null or absent; a value is 422 `not_supported`.
        expires_at (datetime.datetime | None | Unset): Not supported yet. Null or absent; a value is 422
            `not_supported`.
        org_admin (bool | Unset): Whether to save the Organization admin choice, which needs a verified organization
            admin and is not yet applied; accepted only when fine-grained keys are on for the account, otherwise refused as
            an unknown field, as today.
        permissions (ApiKeyPermissions | Unset): Saved per-area permissions, not yet applied when the key is used; Write
            or Run adds Read; duplicates are ignored.
    """

    name: str
    service_account_id: str
    access: ApiKeyAccess | Unset = UNSET
    budget: ApiKeyBudget | None | Unset = UNSET
    expires_at: datetime.datetime | None | Unset = UNSET
    org_admin: bool | Unset = UNSET
    permissions: ApiKeyPermissions | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        from ..models.api_key_budget import ApiKeyBudget

        name = self.name

        service_account_id = self.service_account_id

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

        org_admin = self.org_admin

        permissions: dict[str, Any] | Unset = UNSET
        if not isinstance(self.permissions, Unset):
            permissions = self.permissions.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "name": name,
                "serviceAccountId": service_account_id,
            }
        )
        if access is not UNSET:
            field_dict["access"] = access
        if budget is not UNSET:
            field_dict["budget"] = budget
        if expires_at is not UNSET:
            field_dict["expiresAt"] = expires_at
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
        name = d.pop("name")

        service_account_id = d.pop("serviceAccountId")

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

        org_admin = d.pop("orgAdmin", UNSET)

        _permissions = d.pop("permissions", UNSET)
        permissions: ApiKeyPermissions | Unset
        if isinstance(_permissions, Unset):
            permissions = UNSET
        else:
            permissions = ApiKeyPermissions.from_dict(_permissions)

        create_api_key_request = cls(
            name=name,
            service_account_id=service_account_id,
            access=access,
            budget=budget,
            expires_at=expires_at,
            org_admin=org_admin,
            permissions=permissions,
        )

        return create_api_key_request
