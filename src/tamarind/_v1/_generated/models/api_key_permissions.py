from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

from ..models.api_key_permissions_agent_item import ApiKeyPermissionsAgentItem
from ..models.api_key_permissions_assays_item import ApiKeyPermissionsAssaysItem
from ..models.api_key_permissions_benchmarks_item import ApiKeyPermissionsBenchmarksItem
from ..models.api_key_permissions_custom_tools_item import ApiKeyPermissionsCustomToolsItem
from ..models.api_key_permissions_files_item import ApiKeyPermissionsFilesItem
from ..models.api_key_permissions_finetuned_models_item import ApiKeyPermissionsFinetunedModelsItem
from ..models.api_key_permissions_jobs_item import ApiKeyPermissionsJobsItem
from ..models.api_key_permissions_molecules_item import ApiKeyPermissionsMoleculesItem
from ..models.api_key_permissions_pipelines_item import ApiKeyPermissionsPipelinesItem
from ..models.api_key_permissions_projects_item import ApiKeyPermissionsProjectsItem
from ..types import UNSET, Unset

T = TypeVar("T", bound="ApiKeyPermissions")


@_attrs_define
class ApiKeyPermissions:
    """Saved per-area permissions, not yet applied when the key is used; Write or Run adds Read; duplicates are ignored.

    Attributes:
        agent (list[ApiKeyPermissionsAgentItem] | Unset):
        assays (list[ApiKeyPermissionsAssaysItem] | Unset):
        benchmarks (list[ApiKeyPermissionsBenchmarksItem] | Unset):
        custom_tools (list[ApiKeyPermissionsCustomToolsItem] | Unset):
        files (list[ApiKeyPermissionsFilesItem] | Unset):
        finetuned_models (list[ApiKeyPermissionsFinetunedModelsItem] | Unset):
        jobs (list[ApiKeyPermissionsJobsItem] | Unset):
        molecules (list[ApiKeyPermissionsMoleculesItem] | Unset):
        pipelines (list[ApiKeyPermissionsPipelinesItem] | Unset):
        projects (list[ApiKeyPermissionsProjectsItem] | Unset):
    """

    agent: list[ApiKeyPermissionsAgentItem] | Unset = UNSET
    assays: list[ApiKeyPermissionsAssaysItem] | Unset = UNSET
    benchmarks: list[ApiKeyPermissionsBenchmarksItem] | Unset = UNSET
    custom_tools: list[ApiKeyPermissionsCustomToolsItem] | Unset = UNSET
    files: list[ApiKeyPermissionsFilesItem] | Unset = UNSET
    finetuned_models: list[ApiKeyPermissionsFinetunedModelsItem] | Unset = UNSET
    jobs: list[ApiKeyPermissionsJobsItem] | Unset = UNSET
    molecules: list[ApiKeyPermissionsMoleculesItem] | Unset = UNSET
    pipelines: list[ApiKeyPermissionsPipelinesItem] | Unset = UNSET
    projects: list[ApiKeyPermissionsProjectsItem] | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        agent: list[str] | Unset = UNSET
        if not isinstance(self.agent, Unset):
            agent = []
            for agent_item_data in self.agent:
                agent_item = agent_item_data.value
                agent.append(agent_item)

        assays: list[str] | Unset = UNSET
        if not isinstance(self.assays, Unset):
            assays = []
            for assays_item_data in self.assays:
                assays_item = assays_item_data.value
                assays.append(assays_item)

        benchmarks: list[str] | Unset = UNSET
        if not isinstance(self.benchmarks, Unset):
            benchmarks = []
            for benchmarks_item_data in self.benchmarks:
                benchmarks_item = benchmarks_item_data.value
                benchmarks.append(benchmarks_item)

        custom_tools: list[str] | Unset = UNSET
        if not isinstance(self.custom_tools, Unset):
            custom_tools = []
            for custom_tools_item_data in self.custom_tools:
                custom_tools_item = custom_tools_item_data.value
                custom_tools.append(custom_tools_item)

        files: list[str] | Unset = UNSET
        if not isinstance(self.files, Unset):
            files = []
            for files_item_data in self.files:
                files_item = files_item_data.value
                files.append(files_item)

        finetuned_models: list[str] | Unset = UNSET
        if not isinstance(self.finetuned_models, Unset):
            finetuned_models = []
            for finetuned_models_item_data in self.finetuned_models:
                finetuned_models_item = finetuned_models_item_data.value
                finetuned_models.append(finetuned_models_item)

        jobs: list[str] | Unset = UNSET
        if not isinstance(self.jobs, Unset):
            jobs = []
            for jobs_item_data in self.jobs:
                jobs_item = jobs_item_data.value
                jobs.append(jobs_item)

        molecules: list[str] | Unset = UNSET
        if not isinstance(self.molecules, Unset):
            molecules = []
            for molecules_item_data in self.molecules:
                molecules_item = molecules_item_data.value
                molecules.append(molecules_item)

        pipelines: list[str] | Unset = UNSET
        if not isinstance(self.pipelines, Unset):
            pipelines = []
            for pipelines_item_data in self.pipelines:
                pipelines_item = pipelines_item_data.value
                pipelines.append(pipelines_item)

        projects: list[str] | Unset = UNSET
        if not isinstance(self.projects, Unset):
            projects = []
            for projects_item_data in self.projects:
                projects_item = projects_item_data.value
                projects.append(projects_item)

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if agent is not UNSET:
            field_dict["agent"] = agent
        if assays is not UNSET:
            field_dict["assays"] = assays
        if benchmarks is not UNSET:
            field_dict["benchmarks"] = benchmarks
        if custom_tools is not UNSET:
            field_dict["custom_tools"] = custom_tools
        if files is not UNSET:
            field_dict["files"] = files
        if finetuned_models is not UNSET:
            field_dict["finetuned_models"] = finetuned_models
        if jobs is not UNSET:
            field_dict["jobs"] = jobs
        if molecules is not UNSET:
            field_dict["molecules"] = molecules
        if pipelines is not UNSET:
            field_dict["pipelines"] = pipelines
        if projects is not UNSET:
            field_dict["projects"] = projects

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        _agent = d.pop("agent", UNSET)
        agent: list[ApiKeyPermissionsAgentItem] | Unset = UNSET
        if _agent is not UNSET:
            agent = []
            for agent_item_data in _agent:
                agent_item = ApiKeyPermissionsAgentItem(agent_item_data)

                agent.append(agent_item)

        _assays = d.pop("assays", UNSET)
        assays: list[ApiKeyPermissionsAssaysItem] | Unset = UNSET
        if _assays is not UNSET:
            assays = []
            for assays_item_data in _assays:
                assays_item = ApiKeyPermissionsAssaysItem(assays_item_data)

                assays.append(assays_item)

        _benchmarks = d.pop("benchmarks", UNSET)
        benchmarks: list[ApiKeyPermissionsBenchmarksItem] | Unset = UNSET
        if _benchmarks is not UNSET:
            benchmarks = []
            for benchmarks_item_data in _benchmarks:
                benchmarks_item = ApiKeyPermissionsBenchmarksItem(benchmarks_item_data)

                benchmarks.append(benchmarks_item)

        _custom_tools = d.pop("custom_tools", UNSET)
        custom_tools: list[ApiKeyPermissionsCustomToolsItem] | Unset = UNSET
        if _custom_tools is not UNSET:
            custom_tools = []
            for custom_tools_item_data in _custom_tools:
                custom_tools_item = ApiKeyPermissionsCustomToolsItem(custom_tools_item_data)

                custom_tools.append(custom_tools_item)

        _files = d.pop("files", UNSET)
        files: list[ApiKeyPermissionsFilesItem] | Unset = UNSET
        if _files is not UNSET:
            files = []
            for files_item_data in _files:
                files_item = ApiKeyPermissionsFilesItem(files_item_data)

                files.append(files_item)

        _finetuned_models = d.pop("finetuned_models", UNSET)
        finetuned_models: list[ApiKeyPermissionsFinetunedModelsItem] | Unset = UNSET
        if _finetuned_models is not UNSET:
            finetuned_models = []
            for finetuned_models_item_data in _finetuned_models:
                finetuned_models_item = ApiKeyPermissionsFinetunedModelsItem(
                    finetuned_models_item_data
                )

                finetuned_models.append(finetuned_models_item)

        _jobs = d.pop("jobs", UNSET)
        jobs: list[ApiKeyPermissionsJobsItem] | Unset = UNSET
        if _jobs is not UNSET:
            jobs = []
            for jobs_item_data in _jobs:
                jobs_item = ApiKeyPermissionsJobsItem(jobs_item_data)

                jobs.append(jobs_item)

        _molecules = d.pop("molecules", UNSET)
        molecules: list[ApiKeyPermissionsMoleculesItem] | Unset = UNSET
        if _molecules is not UNSET:
            molecules = []
            for molecules_item_data in _molecules:
                molecules_item = ApiKeyPermissionsMoleculesItem(molecules_item_data)

                molecules.append(molecules_item)

        _pipelines = d.pop("pipelines", UNSET)
        pipelines: list[ApiKeyPermissionsPipelinesItem] | Unset = UNSET
        if _pipelines is not UNSET:
            pipelines = []
            for pipelines_item_data in _pipelines:
                pipelines_item = ApiKeyPermissionsPipelinesItem(pipelines_item_data)

                pipelines.append(pipelines_item)

        _projects = d.pop("projects", UNSET)
        projects: list[ApiKeyPermissionsProjectsItem] | Unset = UNSET
        if _projects is not UNSET:
            projects = []
            for projects_item_data in _projects:
                projects_item = ApiKeyPermissionsProjectsItem(projects_item_data)

                projects.append(projects_item)

        api_key_permissions = cls(
            agent=agent,
            assays=assays,
            benchmarks=benchmarks,
            custom_tools=custom_tools,
            files=files,
            finetuned_models=finetuned_models,
            jobs=jobs,
            molecules=molecules,
            pipelines=pipelines,
            projects=projects,
        )

        return api_key_permissions
