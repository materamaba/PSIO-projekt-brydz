SUITS = {"trefl": "C", "karo": "D", "kier": "H", "pik": "S", "bez atu": "NT"}
NUMBERS_MAP = {"jeden": 1, "dwa": 2, "trzy": 3, "cztery": 4, "pięć": 5, "sześć": 6, "siedem": 7}

FIGURE_WEIGHT = {
    " ": 0, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "T": 10,
    "J": 11, "Q": 12, "K": 13, "A": 14
}
PLAYERS = ["N", "E", "S", "W"]

class GameLogic:
    def __init__(self):
        self.game_phase = "LICYTACJA"
        self.current_player = "N"

        # Do licytacji:
        self.trump_suit = "NT" # kolor atutowy

        # Do rozgrywki:
        self.contract = 6 # bedzie dodana liczba licytacji do tego
        self.played_cards = dict() # karty ktore byly juz zagrane (Słownik np. {"2S":"N", "5H":"E" ...})
        self.declarer_team = [] # druzyna rozgrywajacego czyli ["N", "S"] lub ["E", "W"]
        self.needed_cards_for_trick = 4 # ile kart jeszcze potrzeba do zakonczenia lewy
        self.lead_suit = "" # kolor wylozony przez osobe rozpoczynajaca lewe
        self.game_mistakes = set() # bledy podczas rozgrywki
        self.declaring_side_tricks = 0 # ilosc lew druzyny rozgrywajacego
        self.defending_side_tricks = 0 # ilosc lew obroncow
        self.revoke_colors = {"N": set(), "E": set(), "S": set(), "W": set()} # slownik do wykrywania falszywego renonsu

        self.last_analyzed_state = dict() # ostatni analizowany stan
        self.stable_state_counter = 0
        self.last_stable_state = dict() # ostatni stabilny stan
        self.is_last_stable_state_correct = False # czy ostatni stabilny stan jest poprawny

    def _get_next_player(self, player):
        current_player_index = PLAYERS.index(player)
        return PLAYERS[(current_player_index + 1) % 4]

    def _get_prev_player(self, player):
        current_player_index = PLAYERS.index(player)
        return PLAYERS[(current_player_index - 1) % 4]

    # Licytacja

    # Rozgrywka

    '''Przyjmuje aktualny stan z VideoProcessing i aktualizuje odpowiednio logikę rozgrywki'''
    def process_the_play(self, game_state: dict[str, str]):
        if self.game_phase != "ROZGRYWKA":
            return

        current_state = self._get_stable_state(game_state)
        if current_state is None:
            return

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
            if self.stable_state_counter >= 30:
                self.last_stable_state = game_state
                return game_state

            self.stable_state_counter += 1
        else:
            self.last_analyzed_state = game_state
            self.stable_state_counter = 0

        return None

    def _validate_players_turns(self, game_state: dict[str, str]):
        next_player = self.current_player
        for i in range(self.needed_cards_for_trick):
            next_player = self._get_next_player(next_player)
            if len(game_state[self.current_player]) == 0 and len(game_state[next_player]) > 0:
                return "Gracz " + next_player + " wylozyl karte przy nie swojej turze! Aktualna tura: " + self.current_player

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

        if best_direction in self.declarer_team:
            self.declaring_side_tricks += 1
        else:
            self.defending_side_tricks += 1

        self.current_player = best_direction

    def _is_new_card_better(self, new_card, card):
        if card[1] == self.trump_suit:
            if new_card[1] != self.trump_suit:
                return False
            return FIGURE_WEIGHT[new_card[0]] > FIGURE_WEIGHT[card[0]]

        if card[1] == self.lead_suit:
            if new_card[1] == self.trump_suit:
                return True
            if new_card[1] != self.lead_suit:
                return False
            return FIGURE_WEIGHT[new_card[0]] > FIGURE_WEIGHT[card[0]]

        return False

    # Punktacja
