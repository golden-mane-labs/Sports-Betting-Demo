from unittest.mock import MagicMock, patch

from sportsbettingdemo.core.sport_market_registry import SportMarketRegistrar, SportMarketRegistry
from sportsbettingdemo.utils.sport_market_constants import Sport


class TestSportMarketRegistry:
    """Unit tests for the SportMarketRegistry class."""

    def setup_method(self):
        """Reset the registry before each test."""
        SportMarketRegistry._registry = {}

    def test_register_new_sport(self):
        """Test registering a new sport in the registry."""
        sport = Sport.FOOTBALL
        market_mapping = {"1x2": lambda x: x}

        SportMarketRegistry.register(sport, market_mapping)

        assert sport.value in SportMarketRegistry._registry
        assert "1x2" in SportMarketRegistry._registry[sport.value]
        assert SportMarketRegistry._registry[sport.value]["1x2"] == market_mapping["1x2"]

    def test_register_existing_sport(self):
        """Test adding a market to an already registered sport."""
        sport = Sport.FOOTBALL
        market_mapping1 = {"1x2": lambda x: x}
        market_mapping2 = {"btts": lambda x: x * 2}

        SportMarketRegistry.register(sport, market_mapping1)
        SportMarketRegistry.register(sport, market_mapping2)

        assert sport.value in SportMarketRegistry._registry
        assert "1x2" in SportMarketRegistry._registry[sport.value]
        assert "btts" in SportMarketRegistry._registry[sport.value]
        assert SportMarketRegistry._registry[sport.value]["1x2"] == market_mapping1["1x2"]
        assert SportMarketRegistry._registry[sport.value]["btts"] == market_mapping2["btts"]

    def test_get_market_mapping_existing_sport(self):
        """Test retrieving the mapping for an existing sport."""
        sport = Sport.FOOTBALL
        market_mapping = {"1x2": lambda x: x}
        SportMarketRegistry.register(sport, market_mapping)

        result = SportMarketRegistry.get_market_mapping(sport.value)

        assert result == market_mapping

    def test_get_market_mapping_nonexistent_sport(self):
        """Test retrieving the mapping for a non-existent sport."""
        result = SportMarketRegistry.get_market_mapping("nonexistent_sport")

        assert result == {}


class TestSportMarketRegistrar:
    """Unit tests for the SportMarketRegistrar class."""

    def setup_method(self):
        """Reset the registry before each test."""
        SportMarketRegistry._registry = {}

    def test_create_market_lambda(self):
        """Test the creation of a lambda function for market extraction."""
        main_market = "1X2"
        specific_market = None
        odds_labels = ["1", "X", "2"]

        extractor_mock = MagicMock()
        page_mock = MagicMock()

        lambda_func = SportMarketRegistrar.create_market_lambda(main_market, specific_market, odds_labels)
        lambda_func(extractor_mock, page_mock)

        extractor_mock.extract_market_odds.assert_called_once_with(
            page=page_mock,
            main_market=main_market,
            specific_market=specific_market,
            period="FullTime",
            odds_labels=odds_labels,
            scrape_odds_history=False,
            target_bookmaker=None,
            preview_submarkets_only=False,
            sport=None,
        )

    def test_register_football_markets(self):
        """Test registering markets for football."""
        SportMarketRegistrar.register_football_markets()

        football_markets = SportMarketRegistry.get_market_mapping(Sport.FOOTBALL.value)
        assert "1x2" in football_markets
        assert "btts" in football_markets
        assert "double_chance" in football_markets
        assert "dnb" in football_markets

        assert "over_under_2_5" in football_markets

        assert "european_handicap_-1" in football_markets
        assert "asian_handicap_-1" in football_markets

    def test_register_tennis_markets(self):
        """Test registering markets for tennis."""
        SportMarketRegistrar.register_tennis_markets()

        tennis_markets = SportMarketRegistry.get_market_mapping(Sport.TENNIS.value)

        assert "match_winner" in tennis_markets

        assert "over_under_sets_2_5" in tennis_markets

        assert "over_under_games_22_5" in tennis_markets

        assert any(key.startswith("asian_handicap_") and key.endswith("_games") for key in tennis_markets)

        assert any(key.startswith("asian_handicap_") and key.endswith("_sets") for key in tennis_markets)

        assert "correct_score_2_0" in tennis_markets
        assert "correct_score_0_2" in tennis_markets

    def test_register_basketball_markets(self):
        """Test registering markets for basketball."""
        SportMarketRegistrar.register_basketball_markets()

        basketball_markets = SportMarketRegistry.get_market_mapping(Sport.BASKETBALL.value)

        assert "1x2" in basketball_markets
        assert "home_away" in basketball_markets

        assert any(key.startswith("over_under_games_") for key in basketball_markets)

        assert any(key.startswith("asian_handicap_games_") for key in basketball_markets)

    def test_register_rugby_league_markets(self):
        """Test registering markets for rugby league."""
        SportMarketRegistrar.register_rugby_league_markets()

        rugby_league_markets = SportMarketRegistry.get_market_mapping(Sport.RUGBY_LEAGUE.value)

        assert "1x2" in rugby_league_markets
        assert "home_away" in rugby_league_markets
        assert "dnb" in rugby_league_markets
        assert "double_chance" in rugby_league_markets

        assert "over_under_43_5" in rugby_league_markets

        assert "handicap_-13_5" in rugby_league_markets

    def test_register_rugby_union_markets(self):
        """Test registering markets for rugby union."""
        SportMarketRegistrar.register_rugby_union_markets()

        rugby_union_markets = SportMarketRegistry.get_market_mapping(Sport.RUGBY_UNION.value)

        assert "1x2" in rugby_union_markets
        assert "home_away" in rugby_union_markets
        assert "dnb" in rugby_union_markets
        assert "double_chance" in rugby_union_markets

        assert "over_under_43_5" in rugby_union_markets

        assert "handicap_-13_5" in rugby_union_markets

    def test_register_ice_hockey_markets(self):
        """Test registering markets for ice hockey."""
        SportMarketRegistrar.register_ice_hockey_markets()

        ice_hockey_markets = SportMarketRegistry.get_market_mapping(Sport.ICE_HOCKEY.value)

        assert "1x2" in ice_hockey_markets
        assert "home_away" in ice_hockey_markets
        assert "dnb" in ice_hockey_markets
        assert "btts" in ice_hockey_markets
        assert "double_chance" in ice_hockey_markets

        assert "over_under_5_5" in ice_hockey_markets

    def test_register_baseball_markets(self):
        """Test registering markets for baseball."""
        SportMarketRegistrar.register_baseball_markets()

        baseball_markets = SportMarketRegistry.get_market_mapping(Sport.BASEBALL.value)

        assert "1x2" in baseball_markets
        assert "home_away" in baseball_markets

        assert "over_under_7_5" in baseball_markets

    def test_register_american_football_markets(self):
        """Test registering markets for American Football."""
        SportMarketRegistrar.register_american_football_markets()

        american_football_markets = SportMarketRegistry.get_market_mapping(Sport.AMERICAN_FOOTBALL.value)

        assert "1x2" in american_football_markets
        assert "home_away" in american_football_markets

        assert "over_under_45_5" in american_football_markets
        assert "over_under_25_5" in american_football_markets
        assert "over_under_60_5" in american_football_markets

    def test_register_all_markets(self):
        """Test registering all markets for all sports."""
        with patch.object(SportMarketRegistrar, "register_football_markets") as mock_football:
            with patch.object(SportMarketRegistrar, "register_tennis_markets") as mock_tennis:
                with patch.object(SportMarketRegistrar, "register_basketball_markets") as mock_basketball:
                    with patch.object(SportMarketRegistrar, "register_rugby_league_markets") as mock_rugby_league:
                        with patch.object(SportMarketRegistrar, "register_rugby_union_markets") as mock_rugby_union:
                            with patch.object(SportMarketRegistrar, "register_ice_hockey_markets") as mock_ice_hockey:
                                with patch.object(SportMarketRegistrar, "register_baseball_markets") as mock_baseball:
                                    with patch.object(
                                        SportMarketRegistrar, "register_american_football_markets"
                                    ) as mock_american_football:
                                        SportMarketRegistrar.register_all_markets()

        mock_football.assert_called_once()
        mock_tennis.assert_called_once()
        mock_basketball.assert_called_once()
        mock_rugby_league.assert_called_once()
        mock_rugby_union.assert_called_once()
        mock_ice_hockey.assert_called_once()
        mock_baseball.assert_called_once()
        mock_american_football.assert_called_once()

    def test_register_all_markets_integration(self):
        """Test registering all markets in an integration test"""
        SportMarketRegistrar.register_all_markets()

        for sport in Sport:
            markets = SportMarketRegistry.get_market_mapping(sport.value)
            assert markets, f"No markets registered for {sport.name}"

        assert "1x2" in SportMarketRegistry.get_market_mapping(Sport.FOOTBALL.value)
        assert "match_winner" in SportMarketRegistry.get_market_mapping(Sport.TENNIS.value)
        assert "home_away" in SportMarketRegistry.get_market_mapping(Sport.BASKETBALL.value)
        assert "1x2" in SportMarketRegistry.get_market_mapping(Sport.RUGBY_LEAGUE.value)
        assert "double_chance" in SportMarketRegistry.get_market_mapping(Sport.RUGBY_UNION.value)
        assert "btts" in SportMarketRegistry.get_market_mapping(Sport.ICE_HOCKEY.value)
        assert "home_away" in SportMarketRegistry.get_market_mapping(Sport.BASEBALL.value)
        assert "home_away" in SportMarketRegistry.get_market_mapping(Sport.AMERICAN_FOOTBALL.value)
