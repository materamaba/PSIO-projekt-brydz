SUITS = {"trefl": "C", "karo": "D", "kier": "H", "pik": "S", "bez atu": "NT"}
SUIT_WEIGHT = {"trefl": 1, "karo": 2, "kier": 3, "pik": 4, "bez atu": 5}
NUMBERS_MAP = {"jeden": 1, "dwa": 2, "trzy": 3, "cztery": 4, "pięć": 5, "sześć": 6, "siedem": 7}

FIGURE_WEIGHT = {
    " ": 0, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "T": 10,
    "J": 11, "Q": 12, "K": 13, "A": 14
}
PLAYERS = ["N", "E", "S", "W"]


class GameLogic:
    def __init__(self, dealer: str = "N", vulnerable_ns: bool = False, vulnerable_ew: bool = False):
        self.game_phase = "LICYTACJA"
        self.current_player = dealer

        # Do licytacji:
        self.vulnerability = {"NS": vulnerable_ns, "EW": vulnerable_ew}
        self.auction_history = []
        self.highest_bid = None
        self.first_suit_bidder = {}
        self.double = 1
        self.consecutive_passes = 0
        self.dummy = None
        self.contract_details = None
        self.auction_mistakes = []

        # Do rozgrywki:
        self.played_cards = dict() # karty ktore byly juz zagrane (Słownik np. {"2S":"N", "5H":"E" ...})
        self.needed_cards_for_trick = 4 # ile kart jeszcze potrzeba do zakonczenia lewy
        self.lead_suit = "" # kolor wylozony przez osobe rozpoczynajaca lewe
        self.game_mistakes = set() # bledy podczas rozgrywki
        self.declaring_side_tricks = 0 # ilosc lew druzyny rozgrywajacego
        self.defending_side_tricks = 0 # ilosc lew obroncow
        self.revoke_colors = {"N": set(), "E": set(), "S": set(), "W": set()} # slownik do wykrywania falszywego renonsu

        self.last_analyzed_state = dict() # ostatni analizowany stan
        self.stable_state_counter = 0
        self.is_last_stable_state_correct = False # czy ostatni stabilny stan jest poprawny

    def _get_next_player(self, player):
        current_player_index = PLAYERS.index(player)
        return PLAYERS[(current_player_index + 1) % 4]

    def _get_prev_player(self, player):
        current_player_index = PLAYERS.index(player)
        return PLAYERS[(current_player_index - 1) % 4]

    def _get_pair(self, player: str) -> str:
        return "NS" if player in ("N", "S") else "EW"

    # Licytacja

    def _end_of_auction(self):
        if self.highest_bid is None:
            self.game_phase = "KONIEC"
            return

        level = self.highest_bid[0]
        winner = self.highest_bid[2]
        suit_code = self.highest_bid[3]
        pair = self._get_pair(winner)
        declarer = self.first_suit_bidder[(pair, suit_code)]
        opening_leader = self._get_next_player(declarer)
        dummy = self._get_next_player(opening_leader)

        self.current_player = opening_leader
        self.dummy = dummy
        self.contract_details = {
            "level": level,
            "tricks_required": 6 + level,
            "suit": suit_code,
            "declarer": declarer,
            "declarer_pair": pair,
            "declarer_team": ["N", "S"] if pair == "NS" else ["E", "W"],
            "double": self.double
        }
        self.game_phase = "ROZGRYWKA"

    def process_auction(self, command: str):
        if self.game_phase != "LICYTACJA":
            return

        command = command.strip().lower()
        if command == "kontra" and self.double == 2:
            command = "rekontra"

        if command == "kontra":
            if not self.highest_bid:
                self.auction_mistakes.append(f"Nielegalna kontra: {self.current_player} powod: brak odzywki do skontrowania")
                return
            last_bidder = self.highest_bid[2]
            if self._get_pair(last_bidder) == self._get_pair(self.current_player):
                self.auction_mistakes.append(f"Nielegalna kontra: {self.current_player} powod: nie mozna skontrowac czlonka swojej druzyny")
                return
            if self.double != 1:
                self.auction_mistakes.append(f"Nielegalna kontra: {self.current_player} powod: odzywka jest juz skontrowana")
                return
            self.double = 2
            self.consecutive_passes = 0
            self.auction_history.append((self.current_player, "X"))
        elif command == "rekontra":
            if not self.highest_bid:
                self.auction_mistakes.append(f"Nielegalna rekontra: {self.current_player} powod: brak odzywki do zrekontrowania")
                return
            last_bidder = self.highest_bid[2]
            if self._get_pair(last_bidder) != self._get_pair(self.current_player):
                self.auction_mistakes.append(f"Nielegalna rekontra: {self.current_player} powod: rekontre moze dac tylko skontrowana druzyna")
                return
            if self.double != 2:
                self.auction_mistakes.append(f"Nielegalna rekontra: {self.current_player} powod: odzywka nie zostala skontrowana")
                return
            self.double = 4
            self.consecutive_passes = 0
            self.auction_history.append((self.current_player, "XX"))
        elif command == "pas":
            self.consecutive_passes += 1
            self.auction_history.append((self.current_player, "PASS"))
            if self.highest_bid is None:
                if self.consecutive_passes == 4:
                    self._end_of_auction()
                    return
            else:
                if self.consecutive_passes == 3:
                    self._end_of_auction()
                    return
        else:
            parts = command.split(maxsplit=1)
            if len(parts) != 2:
                self.auction_mistakes.append(f"Niepoprawna odzywka: {self.current_player} odzywka: {command}")
                return
            level_text, suit_text = parts
            level = NUMBERS_MAP.get(level_text)
            suit = SUIT_WEIGHT.get(suit_text)
            if level is None or suit is None:
                self.auction_mistakes.append(f"Niepoprawna odzywka: {self.current_player} odzywka: {command}")
                return
            if self.highest_bid is not None:
                current_bid = (self.highest_bid[0], self.highest_bid[1])
                new_bid = (level, suit)
                if new_bid <= current_bid:
                    self.auction_mistakes.append(f"Niepoprawna odzywka: {self.current_player} odzywka: {command}")
                    return
            suit_code = SUITS.get(suit_text)
            self.highest_bid = (level, suit, self.current_player, suit_code)
            self.double = 1
            self.consecutive_passes = 0
            self.auction_history.append((self.current_player, f"{level}{suit_code}"))
            key = (self._get_pair(self.current_player), suit_code)
            if key not in self.first_suit_bidder:
                self.first_suit_bidder[key] = self.current_player

        self.current_player = self._get_next_player(self.current_player)

    # Rozgrywka

    '''Przyjmuje aktualny stan z VideoProcessing i aktualizuje odpowiednio logikę rozgrywki'''
    def process_the_play(self, game_state: dict[str, str]):
        if self.game_phase != "ROZGRYWKA":
            return

        current_state = self._get_stable_state(game_state)
        if current_state is None:
            return

        if not self.is_last_stable_state_correct and len(current_state[self.current_player]) == 0:
            self.is_last_stable_state_correct = True

        if self.needed_cards_for_trick == 0:
            for cards in current_state.values():
                if len(cards) != 0:
                    return
            self.needed_cards_for_trick = 4

        turn_validation_result = self._validate_players_turns(current_state)
        if turn_validation_result == "OK":
            self.is_last_stable_state_correct = True
        else:
            if self.is_last_stable_state_correct:
                self.is_last_stable_state_correct = False
                self._add_new_mistake(turn_validation_result)
            return

        if not self._did_current_player_put_card(current_state):
            return

        card_count_validation_result = self._validate_cards_count(current_state)
        if card_count_validation_result == "OK":
            self.is_last_stable_state_correct = True
        else:
            if self.is_last_stable_state_correct:
                self.is_last_stable_state_correct = False
                self._add_new_mistake(card_count_validation_result)
            return

        new_card = current_state[self.current_player][0]

        if new_card in self.played_cards:
            self._add_new_mistake("Karta " + new_card + " zostala zagrana ponownie!")
            return

        if self.needed_cards_for_trick == 4:
            self.lead_suit = new_card[1]

        revoke_validation_result = self._validate_revoke(new_card)
        if revoke_validation_result != "OK":
            self._add_new_mistake(revoke_validation_result)

        self.played_cards[new_card] = self.current_player
        self.needed_cards_for_trick -= 1
        self.current_player = self._get_next_player(self.current_player)

        if self.needed_cards_for_trick == 0:
            self._process_trick(current_state)

        if self.declaring_side_tricks + self.defending_side_tricks == 13:
            self.game_phase = "KONIEC"

    def _get_stable_state(self, game_state: dict[str, str]):
        if self.last_analyzed_state == game_state:
            if self.stable_state_counter >= 5:
                return game_state

            self.stable_state_counter += 1
        else:
            self.last_analyzed_state = game_state
            self.stable_state_counter = 0

        return None

    def _validate_players_turns(self, game_state: dict[str, str]):
        next_player = self.current_player
        for i in range(self.needed_cards_for_trick - 1):
            next_player = self._get_next_player(next_player)
            if len(game_state[self.current_player]) == 0 and len(game_state[next_player]) > 0:
                return "Gracz " + next_player + " wylozyl karte przy nie swojej turze!"

        return "OK"

    def _did_current_player_put_card(self, game_state: dict[str, str]):
        player = self.current_player
        if len(game_state[player]) == 0:
            return False

        return True

    def _validate_cards_count(self, game_state: dict[str, str]):
        prev_players_num = 4 - self.needed_cards_for_trick
        player = self.current_player

        for i in range(prev_players_num + 1):
            if len(game_state[player]) != 1:
                return "Nieprawidlowa liczba kart wylozonych u gracza " + player + "! (Powinna byc tylko 1 karta)"

            player = self._get_prev_player(player)

        return "OK"

    def _validate_revoke(self, new_card):
        if new_card[1] != self.lead_suit:
            if self.lead_suit in self.revoke_colors[self.current_player]:
                return "Gracz " + self.current_player + " wykonal falszywy renons! Kolor: " + self.lead_suit
            self.revoke_colors[self.current_player].add(self.lead_suit)

        return "OK"

    def _add_new_mistake(self, mistake):
        trick_num = self.declaring_side_tricks + self.defending_side_tricks + 1
        self.game_mistakes.add("Blad przy lewie nr " + str(trick_num) + ": " + mistake)

    def _process_trick(self, game_state: dict[str, str]):
        best_card = game_state[self.current_player][0]
        best_direction = self.current_player

        for direction, cards in game_state.items():
            card = cards[0]
            if self._is_new_card_better(card, best_card):
                best_card = card
                best_direction = direction

        if best_direction in self.contract_details["declarer_team"]:
            self.declaring_side_tricks += 1
        else:
            self.defending_side_tricks += 1

        self.current_player = best_direction

    def _is_new_card_better(self, new_card, card):
        trump_suit = self.contract_details["suit"]

        if card[1] == trump_suit:
            if new_card[1] != trump_suit:
                return False
            return FIGURE_WEIGHT[new_card[0]] > FIGURE_WEIGHT[card[0]]

        if card[1] == self.lead_suit:
            if new_card[1] == trump_suit:
                return True
            if new_card[1] != self.lead_suit:
                return False
            return FIGURE_WEIGHT[new_card[0]] > FIGURE_WEIGHT[card[0]]

        return False

    # Punktacja