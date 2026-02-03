from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sportsbettingdemo.core.browser_helper import BrowserHelper
from sportsbettingdemo.core.betting_site_market_extractor import BettingSiteMarketExtractor
from sportsbettingdemo.core.sport_market_registry import SportMarketRegistry

SAMPLE_HTML_ODDS = """
<div class="border-black-borders flex h-9">
    <img class="bookmaker-logo" title="Bookmaker1">
    <div class="flex-center flex-col font-bold">1.90</div>
    <div class="flex-center flex-col font-bold">3.50</div>
    <div class="flex-center flex-col font-bold">4.20</div>
</div>
<div class="border-black-borders flex h-9">
    <img class="bookmaker-logo" title="Bookmaker2">
    <div class="flex-center flex-col font-bold">1.85</div>
    <div class="flex-center flex-col font-bold">3.60</div>
    <div class="flex-center flex-col font-bold">4.10</div>
</div>
"""

SAMPLE_HTML_ODDS_HISTORY = """
<div>
    <h3>Odds movement</h3>
    <div class="flex flex-col gap-1">
        <div class="flex gap-3">
            <div class="font-normal">10 Jun, 14:30</div>
        </div>
        <div class="flex gap-3">
            <div class="font-normal">10 Jun, 12:00</div>
        </div>
    </div>
    <div class="flex flex-col gap-1">
        <div class="font-bold">1.95</div>
        <div class="font-bold">1.90</div>
    </div>
    <div class="mt-2 gap-1">
        <div class="flex gap-1">
            <div>10 Jun, 08:00</div>
            <div class="font-bold">1.85</div>
        </div>
    </div>
</div>
"""


class TestBettingSiteMarketExtractor:
    """Unit tests for the BettingSiteMarketExtractor class."""

    @pytest.fixture
    def browser_helper_mock(self):
        """Create a mock for BrowserHelper."""
        mock = MagicMock(spec=BrowserHelper)
        return mock

    @pytest.fixture
    def extractor(self, browser_helper_mock):
        """Create an instance of BettingSiteMarketExtractor with a mocked BrowserHelper."""
        return BettingSiteMarketExtractor(browser_helper_mock)

    @pytest.fixture
    def page_mock(self):
        """Create a mock for the Playwright page."""
        mock = AsyncMock()
        mock.content = AsyncMock(return_value=SAMPLE_HTML_ODDS)
        mock.wait_for_timeout = AsyncMock()
        return mock

    @pytest.mark.asyncio
    async def test_parse_market_odds(self, extractor):
        """Test parsing odds from known HTML."""
        odds_labels = ["1", "X", "2"]

        result = extractor.odds_parser.parse_market_odds(SAMPLE_HTML_ODDS, "FullTime", odds_labels)

        assert len(result) == 2
        assert result[0]["bookmaker_name"] == "Bookmaker1"
        assert result[0]["1"] == "1.90"
        assert result[0]["X"] == "3.50"
        assert result[0]["2"] == "4.20"
        assert result[0]["period"] == "FullTime"
        assert result[1]["bookmaker_name"] == "Bookmaker2"

    @pytest.mark.asyncio
    async def test_parse_market_odds_with_target_bookmaker(self, extractor):
        """Test parsing odds with a specific target bookmaker."""
        odds_labels = ["1", "X", "2"]
        target_bookmaker = "Bookmaker1"

        result = extractor.odds_parser.parse_market_odds(SAMPLE_HTML_ODDS, "FullTime", odds_labels, target_bookmaker)

        assert len(result) == 1
        assert result[0]["bookmaker_name"] == "Bookmaker1"
        assert result[0]["1"] == "1.90"
        assert result[0]["X"] == "3.50"
        assert result[0]["2"] == "4.20"

    @pytest.mark.asyncio
    async def test_parse_market_odds_no_bookmakers(self, extractor):
        """Test parsing odds when no bookmakers are found."""
        odds_labels = ["1", "X", "2"]
        empty_html = "<div>No bookmakers found</div>"

        result = extractor.odds_parser.parse_market_odds(empty_html, "FullTime", odds_labels)

        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_parse_market_odds_missing_data(self, extractor):
        """Test parsing odds when a bookmaker has incomplete data."""
        odds_labels = ["1", "X", "2", "Extras"]

        result = extractor.odds_parser.parse_market_odds(SAMPLE_HTML_ODDS, "FullTime", odds_labels)

        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_parse_market_odds_error_handling(self, extractor):
        """Test error handling during odds parsing."""
        odds_labels = ["1", "X", "2"]
        broken_html = """
        <div class="border-black-borders flex h-9">
            <img class="bookmaker-logo" title="Bookmaker1">
            <!-- Data manquante/corrompue -->
        </div>
        """

        result = extractor.odds_parser.parse_market_odds(broken_html, "FullTime", odds_labels)

        assert len(result) == 0

    def test_parse_odds_history_modal(self, extractor):
        """Test parsing odds history from a modal HTML."""
        with patch("sportsbettingdemo.core.market_extraction.odds_parser.datetime") as mock_datetime:
            mock_now = MagicMock()
            mock_now.year = 2025
            mock_datetime.now.return_value = mock_now
            mock_datetime.strptime.side_effect = lambda *args, **kwargs: datetime.strptime(*args, **kwargs)

            result = extractor.odds_parser.parse_odds_history_modal(SAMPLE_HTML_ODDS_HISTORY)

            assert "odds_history" in result
            assert len(result["odds_history"]) == 2
            assert result["odds_history"][0]["odds"] == 1.95
            assert result["odds_history"][1]["odds"] == 1.90

            assert "opening_odds" in result

    def test_parse_odds_history_modal_invalid_html(self, extractor):
        """Test parsing odds history from invalid HTML."""
        with patch("sportsbettingdemo.core.market_extraction.odds_parser.datetime") as mock_datetime:
            mock_now = MagicMock()
            mock_now.year = 2025
            mock_datetime.now.return_value = mock_now
            mock_datetime.strptime.side_effect = lambda *args, **kwargs: datetime.strptime(*args, **kwargs)

            invalid_html = "<div>Invalid HTML content</div>"
            result = extractor.odds_parser.parse_odds_history_modal(invalid_html)

            assert result == {}

    def test_parse_odds_history_modal_invalid_date(self, extractor):
        """Test parsing odds history with invalid date format."""
        with patch("sportsbettingdemo.core.market_extraction.odds_parser.datetime") as mock_datetime:
            mock_now = MagicMock()
            mock_now.year = 2025
            mock_datetime.now.return_value = mock_now
            mock_datetime.strptime.side_effect = ValueError("Invalid date format")

            result = extractor.odds_parser.parse_odds_history_modal(SAMPLE_HTML_ODDS_HISTORY)

            assert "odds_history" in result
            assert len(result["odds_history"]) == 0

    @pytest.mark.asyncio
    async def test_extract_market_odds(self, extractor, page_mock, browser_helper_mock):
        """Test complete extraction of odds for a given market."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(return_value=True)
        extractor.odds_parser.parse_market_odds = MagicMock(
            return_value=[{"bookmaker_name": "Bookmaker1", "1": "1.90", "X": "3.50", "2": "4.20", "period": "FullTime"}]
        )

        mock_active_tab = AsyncMock()
        mock_active_tab.text_content = AsyncMock(return_value="1X2")
        page_mock.query_selector = AsyncMock(return_value=mock_active_tab)
        page_mock.content = AsyncMock(return_value="<div>test</div>")

        main_market = "1X2"
        odds_labels = ["1", "X", "2"]

        result = await extractor.extract_market_odds(page=page_mock, main_market=main_market, odds_labels=odds_labels)

        browser_helper_mock.navigate_to_market_tab.assert_called_once_with(
            page=page_mock, market_tab_name=main_market, timeout=extractor.DEFAULT_TIMEOUT
        )
        extractor.odds_parser.parse_market_odds.assert_called_once()
        assert len(result) == 1
        assert result[0]["bookmaker_name"] == "Bookmaker1"

    @pytest.mark.asyncio
    async def test_extract_market_odds_with_specific_market(self, extractor, page_mock, browser_helper_mock):
        """Test extracting odds with a specific sub-market."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(return_value=True)
        browser_helper_mock.scroll_until_visible_and_click_parent = AsyncMock(return_value=True)
        extractor.odds_parser.parse_market_odds = MagicMock(
            return_value=[
                {"bookmaker_name": "Bookmaker1", "odds_over": "1.90", "odds_under": "1.90", "period": "FullTime"}
            ]
        )

        mock_active_tab = AsyncMock()
        mock_active_tab.text_content = AsyncMock(return_value="Over/Under")
        page_mock.query_selector = AsyncMock(return_value=mock_active_tab)
        page_mock.content = AsyncMock(return_value="<div>test</div>")

        main_market = "Over/Under"
        specific_market = "Over/Under +2.5"
        odds_labels = ["odds_over", "odds_under"]

        result = await extractor.extract_market_odds(
            page=page_mock, main_market=main_market, specific_market=specific_market, odds_labels=odds_labels
        )

        browser_helper_mock.navigate_to_market_tab.assert_called_once()
        browser_helper_mock.scroll_until_visible_and_click_parent.assert_called()
        assert len(result) == 1
        assert result[0]["bookmaker_name"] == "Bookmaker1"

    @pytest.mark.asyncio
    async def test_extract_market_odds_tab_not_found(self, extractor, page_mock, browser_helper_mock):
        """Test behavior when the market tab is not found."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(return_value=False)

        page_mock.query_selector = AsyncMock(return_value=None)

        result = await extractor.extract_market_odds(
            page=page_mock, main_market="NonExistentMarket", odds_labels=["1", "X", "2"]
        )

        assert result == []

    @pytest.mark.asyncio
    async def test_extract_market_odds_specific_market_not_found(self, extractor, page_mock, browser_helper_mock):
        """Test behavior when the specific market is not found."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(return_value=True)
        browser_helper_mock.scroll_until_visible_and_click_parent = AsyncMock(return_value=False)

        mock_active_tab = AsyncMock()
        mock_active_tab.text_content = AsyncMock(return_value="Over/Under")
        page_mock.query_selector = AsyncMock(return_value=mock_active_tab)

        result = await extractor.extract_market_odds(
            page=page_mock,
            main_market="Over/Under",
            specific_market="NonExistentSpecificMarket",
            odds_labels=["odds_over", "odds_under"],
        )

        assert result == []

    @pytest.mark.asyncio
    async def test_extract_market_odds_with_odds_history(self, extractor, page_mock, browser_helper_mock):
        """Test extracting odds with odds history."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(return_value=True)
        extractor.odds_parser.parse_market_odds = MagicMock(
            return_value=[{"bookmaker_name": "Bookmaker1", "1": "1.90", "X": "3.50", "2": "4.20", "period": "FullTime"}]
        )
        extractor.odds_history_extractor.extract_odds_history_for_bookmaker = AsyncMock(
            return_value=[SAMPLE_HTML_ODDS_HISTORY]
        )
        extractor.odds_parser.parse_odds_history_modal = MagicMock(
            return_value={
                "odds_history": [{"timestamp": "2025-06-10T14:30:00", "odds": 1.95}],
                "opening_odds": {"timestamp": "2025-06-10T08:00:00", "odds": 1.85},
            }
        )

        mock_active_tab = AsyncMock()
        mock_active_tab.text_content = AsyncMock(return_value="1X2")
        page_mock.query_selector = AsyncMock(return_value=mock_active_tab)
        page_mock.content = AsyncMock(return_value="<div>test</div>")

        result = await extractor.extract_market_odds(
            page=page_mock, main_market="1X2", odds_labels=["1", "X", "2"], scrape_odds_history=True
        )

        extractor.odds_history_extractor.extract_odds_history_for_bookmaker.assert_called_once()
        extractor.odds_parser.parse_odds_history_modal.assert_called_once()
        assert len(result) == 1
        assert "odds_history_data" in result[0]
        assert result[0]["odds_history_data"][0]["odds_history"][0]["odds"] == 1.95

    @pytest.mark.asyncio
    async def test_extract_market_odds_exception(self, extractor, page_mock, browser_helper_mock):
        """Test handling of exceptions during market extraction."""
        browser_helper_mock.navigate_to_market_tab = AsyncMock(side_effect=Exception("Test exception"))

        result = await extractor.extract_market_odds(page=page_mock, main_market="1X2", odds_labels=["1", "X", "2"])

        assert result == []

    @pytest.mark.asyncio
    async def test_extract_odds_history_for_bookmaker(self, extractor, page_mock):
        """Test extracting odds history for a specific bookmaker."""
        bookmaker_name = "Bookmaker1"

        bookmaker_row = AsyncMock()
        logo_img = AsyncMock()
        logo_img.get_attribute = AsyncMock(return_value=bookmaker_name)
        bookmaker_row.query_selector = AsyncMock(return_value=logo_img)

        odds_block = AsyncMock()
        bookmaker_row.query_selector_all = AsyncMock(return_value=[odds_block])

        page_mock.query_selector_all = AsyncMock(return_value=[bookmaker_row])
        page_mock.wait_for_selector = AsyncMock()

        modal_wrapper = AsyncMock()
        modal_element = AsyncMock()
        modal_element.inner_html = AsyncMock(return_value=SAMPLE_HTML_ODDS_HISTORY)
        modal_wrapper.as_element = MagicMock(return_value=modal_element)

        page_mock.wait_for_selector.return_value.evaluate_handle.return_value = modal_wrapper

        result = await extractor.odds_history_extractor.extract_odds_history_for_bookmaker(page_mock, bookmaker_name)

        assert len(result) == 1
        assert result[0] == SAMPLE_HTML_ODDS_HISTORY

    @pytest.mark.asyncio
    async def test_extract_odds_history_for_bookmaker_no_match(self, extractor, page_mock):
        """Test extraction when no matching bookmaker is found."""
        bookmaker_name = "NonExistentBookmaker"

        bookmaker_row = AsyncMock()
        logo_img = AsyncMock()
        logo_img.get_attribute = AsyncMock(return_value="DifferentBookmaker")
        bookmaker_row.query_selector = AsyncMock(return_value=logo_img)

        page_mock.query_selector_all = AsyncMock(return_value=[bookmaker_row])

        result = await extractor.odds_history_extractor.extract_odds_history_for_bookmaker(page_mock, bookmaker_name)

        assert result == []

    @pytest.mark.asyncio
    async def test_extract_odds_history_for_bookmaker_exception(self, extractor, page_mock):
        """Test error handling when an exception occurs during odds history extraction."""
        bookmaker_name = "Bookmaker1"

        page_mock.query_selector_all = AsyncMock(side_effect=Exception("Test exception"))

        result = await extractor.odds_history_extractor.extract_odds_history_for_bookmaker(page_mock, bookmaker_name)

        assert result == []

    @pytest.mark.asyncio
    async def test_scrape_markets(self, extractor, page_mock):
        """Test scraping multiple markets for a match."""
        mock_market_func = AsyncMock(return_value=[{"bookmaker_name": "Bookmaker1"}])

        with patch.object(SportMarketRegistry, "get_market_mapping") as mock_get_mapping:
            mock_get_mapping.return_value = {"1x2": mock_market_func, "btts": mock_market_func}

            result = await extractor.scrape_markets(
                page=page_mock, sport="football", markets=["1x2", "btts", "nonexistent_market"]
            )

        assert "1x2_market" in result
        assert "btts_market" in result
        assert "nonexistent_market_market" not in result
        assert mock_market_func.call_count == 2

    @pytest.mark.asyncio
    async def test_scrape_markets_with_exception(self, extractor, page_mock):
        """Test scraping markets where one market throws an exception."""
        mock_success_func = AsyncMock(return_value=[{"bookmaker_name": "Bookmaker1"}])
        mock_error_func = AsyncMock(side_effect=Exception("Test exception"))

        with patch.object(SportMarketRegistry, "get_market_mapping") as mock_get_mapping:
            mock_get_mapping.return_value = {"1x2": mock_success_func, "btts": mock_error_func}

            result = await extractor.scrape_markets(page=page_mock, sport="football", markets=["1x2", "btts"])

        assert "1x2_market" in result
        assert "btts_market" in result
        assert result["1x2_market"] is not None
        assert result["btts_market"] is None
