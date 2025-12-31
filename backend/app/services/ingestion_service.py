"""Data ingestion service for fetching tenders from government portals."""

import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential
import json
import re

from app.core.config import settings
from app.services.embedding_service import get_embedding_service
from app.services.llm_service import get_llm_service


class TenderIngestionService:
    """Service for ingesting tender data from various government sources."""

    def __init__(self):
        self.embedding_service = get_embedding_service()
        self.sources = {
            "gem": self._fetch_gem_tenders,
            "eprocure": self._fetch_eprocure_tenders,
            "state_portals": self._fetch_state_portal_tenders,
        }

    async def ingest_all_sources(self) -> Dict[str, int]:
        """Ingest tenders from all configured sources."""
        results = {}
        for source_name, fetch_func in self.sources.items():
            try:
                tenders = await fetch_func()
                results[source_name] = len(tenders)
            except Exception as e:
                results[source_name] = f"Error: {str(e)}"
        return results

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _fetch_gem_tenders(self) -> List[Dict[str, Any]]:
        """Fetch tenders from Government e-Marketplace (GeM)."""
        tenders = []

        # GeM API endpoints (simulated - actual API requires registration)
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # This is a placeholder - actual GeM API requires authentication
                # In production, use proper GeM API credentials
                response = await client.get(
                    f"{settings.GEM_API_URL}/bids/search",
                    params={
                        "status": "active",
                        "page": 1,
                        "limit": 100,
                    },
                    headers={"Accept": "application/json"},
                )

                if response.status_code == 200:
                    data = response.json()
                    for item in data.get("bids", []):
                        tender = self._normalize_gem_tender(item)
                        if tender:
                            tenders.append(tender)
            except httpx.HTTPError:
                # Fallback to web scraping if API unavailable
                tenders = await self._scrape_gem_portal()

        return tenders

    async def _scrape_gem_portal(self) -> List[Dict[str, Any]]:
        """Scrape GeM portal for tender information."""
        tenders = []

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    "https://gem.gov.in/bidding",
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; TenderDoot/1.0)"
                    },
                )

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "lxml")
                    # Parse tender listings from HTML
                    tender_cards = soup.select(".bid-card, .tender-item")

                    for card in tender_cards[:50]:  # Limit to 50 per batch
                        tender = self._parse_gem_card(card)
                        if tender:
                            tenders.append(tender)
        except Exception:
            pass

        return tenders

    def _parse_gem_card(self, card) -> Optional[Dict[str, Any]]:
        """Parse a tender card from GeM portal HTML."""
        try:
            title_elem = card.select_one(".bid-title, h3, .title")
            org_elem = card.select_one(".organization, .dept-name")
            value_elem = card.select_one(".value, .amount")
            deadline_elem = card.select_one(".deadline, .end-date")
            bid_id_elem = card.select_one(".bid-id, .tender-id")

            if not title_elem:
                return None

            tender = {
                "external_id": f"GEM-{bid_id_elem.get_text(strip=True) if bid_id_elem else datetime.now().timestamp()}",
                "title": title_elem.get_text(strip=True),
                "organization": org_elem.get_text(strip=True) if org_elem else None,
                "source": "gem",
                "source_url": card.get("href", "https://gem.gov.in"),
            }

            if value_elem:
                value_text = value_elem.get_text(strip=True)
                tender["estimated_value"] = self._parse_value(value_text)

            if deadline_elem:
                tender["submission_deadline"] = self._parse_date(
                    deadline_elem.get_text(strip=True)
                )

            return tender
        except Exception:
            return None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _fetch_eprocure_tenders(self) -> List[Dict[str, Any]]:
        """Fetch tenders from Central Public Procurement Portal (eProcure)."""
        tenders = []

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    "https://eprocure.gov.in/eprocure/app?page=FrontEndTendersByOrganisation",
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; TenderDoot/1.0)"
                    },
                )

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "lxml")
                    tender_rows = soup.select("table tr, .tender-row")

                    for row in tender_rows[1:51]:  # Skip header, limit to 50
                        tender = self._parse_eprocure_row(row)
                        if tender:
                            tenders.append(tender)
        except Exception:
            pass

        return tenders

    def _parse_eprocure_row(self, row) -> Optional[Dict[str, Any]]:
        """Parse a tender row from eProcure portal."""
        try:
            cells = row.select("td")
            if len(cells) < 4:
                return None

            tender = {
                "external_id": f"CPPP-{cells[0].get_text(strip=True)}",
                "title": cells[1].get_text(strip=True) if len(cells) > 1 else "Unknown",
                "organization": cells[2].get_text(strip=True) if len(cells) > 2 else None,
                "source": "eprocure",
                "source_url": "https://eprocure.gov.in",
            }

            if len(cells) > 3:
                tender["submission_deadline"] = self._parse_date(
                    cells[3].get_text(strip=True)
                )

            if len(cells) > 4:
                tender["estimated_value"] = self._parse_value(
                    cells[4].get_text(strip=True)
                )

            return tender
        except Exception:
            return None

    async def _fetch_state_portal_tenders(self) -> List[Dict[str, Any]]:
        """Fetch tenders from various state government portals."""
        # State portal URLs - can be extended
        state_portals = {
            "maharashtra": "https://mahatenders.gov.in",
            "karnataka": "https://eproc.karnataka.gov.in",
            "tamil_nadu": "https://tntenders.gov.in",
            "delhi": "https://govtprocurement.delhi.gov.in",
            "gujarat": "https://nprocure.com",
        }

        all_tenders = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = [
                self._fetch_state_tenders(client, state, url)
                for state, url in state_portals.items()
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            for result in results:
                if isinstance(result, list):
                    all_tenders.extend(result)

        return all_tenders

    async def _fetch_state_tenders(
        self, client: httpx.AsyncClient, state: str, portal_url: str
    ) -> List[Dict[str, Any]]:
        """Fetch tenders from a specific state portal."""
        tenders = []

        try:
            response = await client.get(
                portal_url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; TenderDoot/1.0)"},
                follow_redirects=True,
            )

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "lxml")
                tender_elements = soup.select(
                    ".tender-item, .bid-row, table.tenders tr"
                )

                for elem in tender_elements[:20]:  # Limit per state
                    tender = self._parse_generic_tender(elem, state, portal_url)
                    if tender:
                        tenders.append(tender)
        except Exception:
            pass

        return tenders

    def _parse_generic_tender(
        self, element, state: str, source_url: str
    ) -> Optional[Dict[str, Any]]:
        """Generic tender parser for various portal formats."""
        try:
            # Try common selectors
            title = None
            for selector in [".title", "h3", "h4", ".tender-title", "a"]:
                elem = element.select_one(selector)
                if elem:
                    title = elem.get_text(strip=True)
                    break

            if not title or len(title) < 10:
                return None

            tender = {
                "external_id": f"{state.upper()}-{hash(title) % 1000000}",
                "title": title,
                "state": state.replace("_", " ").title(),
                "source": f"state_{state}",
                "source_url": source_url,
            }

            # Try to extract organization
            for selector in [".org", ".department", ".ministry"]:
                elem = element.select_one(selector)
                if elem:
                    tender["organization"] = elem.get_text(strip=True)
                    break

            # Try to extract value
            for selector in [".value", ".amount", ".cost"]:
                elem = element.select_one(selector)
                if elem:
                    tender["estimated_value"] = self._parse_value(
                        elem.get_text(strip=True)
                    )
                    break

            # Try to extract deadline
            for selector in [".deadline", ".date", ".closing"]:
                elem = element.select_one(selector)
                if elem:
                    tender["submission_deadline"] = self._parse_date(
                        elem.get_text(strip=True)
                    )
                    break

            return tender
        except Exception:
            return None

    def _normalize_gem_tender(self, raw_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Normalize GeM API response to standard tender format."""
        try:
            return {
                "external_id": f"GEM-{raw_data.get('bidId', raw_data.get('id'))}",
                "title": raw_data.get("title", raw_data.get("bidTitle")),
                "description": raw_data.get("description", raw_data.get("bidDescription")),
                "organization": raw_data.get("buyerOrg", raw_data.get("organization")),
                "department": raw_data.get("department"),
                "tender_type": raw_data.get("bidType", "Open"),
                "category": raw_data.get("category", raw_data.get("productCategory")),
                "estimated_value": raw_data.get("estimatedValue", raw_data.get("value")),
                "location": raw_data.get("deliveryLocation"),
                "state": raw_data.get("state"),
                "publish_date": self._parse_date(raw_data.get("publishDate")),
                "submission_deadline": self._parse_date(raw_data.get("bidEndDate", raw_data.get("deadline"))),
                "source": "gem",
                "source_url": f"https://gem.gov.in/bid/{raw_data.get('bidId', '')}",
                "emd_amount": raw_data.get("emdAmount"),
            }
        except Exception:
            return None

    def _parse_value(self, value_str: str) -> Optional[float]:
        """Parse monetary value from string."""
        if not value_str:
            return None

        try:
            # Remove currency symbols and commas
            cleaned = re.sub(r"[₹,Rs\.INR\s]", "", value_str, flags=re.IGNORECASE)

            # Handle lakhs and crores
            if "lakh" in value_str.lower() or "lac" in value_str.lower():
                num = float(re.search(r"[\d.]+", cleaned).group())
                return num * 100000
            elif "crore" in value_str.lower() or "cr" in value_str.lower():
                num = float(re.search(r"[\d.]+", cleaned).group())
                return num * 10000000

            return float(cleaned)
        except Exception:
            return None

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date from various formats."""
        if not date_str:
            return None

        date_formats = [
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d %b %Y",
            "%d %B %Y",
            "%d-%b-%Y",
            "%Y-%m-%dT%H:%M:%S",
            "%d-%m-%Y %H:%M",
        ]

        for fmt in date_formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except ValueError:
                continue

        return None

    async def process_and_embed_tender(
        self, tender_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process tender data and generate embedding."""
        # Create searchable text
        text = self.embedding_service.create_tender_text(
            title=tender_data.get("title", ""),
            description=tender_data.get("description"),
            organization=tender_data.get("organization"),
            category=tender_data.get("category"),
            eligibility=tender_data.get("eligibility_criteria"),
        )

        # Generate embedding
        tender_data["embedding"] = self.embedding_service.embed_text(text)

        # Generate summary if LLM is available and description exists
        if tender_data.get("description") and len(tender_data["description"]) > 100:
            try:
                llm = get_llm_service()
                tender_data["summary"] = llm.generate_tender_summary(tender_data)
            except Exception:
                pass

        return tender_data

    async def classify_nic_code(self, tender_data: Dict[str, Any]) -> Optional[str]:
        """Classify tender into appropriate NIC code using LLM."""
        if tender_data.get("nic_code"):
            return tender_data["nic_code"]

        try:
            llm = get_llm_service()
            suggestions = llm.suggest_nic_codes(
                business_description=f"{tender_data.get('title', '')} {tender_data.get('description', '')}",
                capabilities=tender_data.get("category"),
            )
            if suggestions:
                return suggestions[0].get("code")
        except Exception:
            pass

        return None


_ingestion_service: Optional[TenderIngestionService] = None


def get_ingestion_service() -> TenderIngestionService:
    """Get singleton instance of ingestion service."""
    global _ingestion_service
    if _ingestion_service is None:
        _ingestion_service = TenderIngestionService()
    return _ingestion_service
