import importlib
import inspect
from typing import List, Dict, Any

class ConfigLoader:
    def __init__(self, config_module_path: str):
        """
        :param config_module_path: Module path like 'config' (assumes config.py is importable)
        """
        self.config_module = importlib.import_module(config_module_path)
        self.flat_table_configs = self._flatten_config()

    def _flatten_config(self) -> List[Dict[str, Any]]:
        """
        Flattens the top-level grouped dictionaries into a flat list of table configs
        with an added 'table_key' field to identify them.
        """
        flat_list = []
        for group_key in dir(self.config_module):
            if group_key.startswith("__"):
                continue
            group = getattr(self.config_module, group_key)
            if isinstance(group, dict):
                for table_key, table_config in group.items():
                    table_config["table_key"] = table_key
                    flat_list.append(table_config)
        return flat_list

    def get_grouped_configs(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Groups all configs by their 'group' field (e.g., playerInningStat, matches).
        """
        grouped = {}
        for cfg in self.flat_table_configs:
            group = cfg.get("group", cfg["table_key"])
            if group not in grouped:
                grouped[group] = []
            grouped[group].append(cfg)
        return grouped

    def get_scraper_instance(self, scraping_type: str):
        """
        Returns an instance of the appropriate scraper class based on scrapingType (e.g., 'espn_scraper').
        Assumes all scraper classes are in extractor.py.
        """
        scraper_module = importlib.import_module("extractor")
        for _, cls in inspect.getmembers(scraper_module, inspect.isclass):
            if scraping_type.replace("_", "").lower() in cls.__name__.lower():
                return cls()
        raise ValueError(f"No scraper class found for scrapingType: {scraping_type}")

    def get_transform_function(self, transform_name: str):
        """
        Returns the transformation function from transformer.py by name.
        """
        transform_module = importlib.import_module("transformer")
        return getattr(transform_module, transform_name, None)

    def get_all_configs(self) -> List[Dict[str, Any]]:
        """
        Returns the full list of flattened table configs.
        """
       

        return self.flat_table_configs


    