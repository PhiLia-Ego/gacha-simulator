import random
from gacha_item import GachaItem
from typing import List

class Gacha:
    def __init__(self, name: str):
        self.name = name
    
    def __call__(self, *args, **kwds):
        return self.pull(*args, **kwds)

    def pull(self):
        raise NotImplementedError("Pull method must be implemented by subclasses")

    def desc(self, verbose: bool = False):
        raise NotImplementedError("Desc method must be implemented by subclasses")

    @classmethod
    def from_prev_event(cls, event_obj: "Gacha"):
        # This method is used to create a new Gacha instance based on the status of a previous event's Gacha.
        raise NotImplementedError("from_prev_event method must be implemented by subclasses")
    
    def to_next_event(self):
        # This method is used to create a new Gacha instance for the next event based on the current status.
        return self.from_prev_event(self)

    def __random_choice__(self, items: List[GachaItem], weights: List[float]) -> GachaItem:
        return random.choices(items, weights=weights)[0]
    
    def __random__(self, ceil: float = 1, floor: float = 0) -> float:
        return random.uniform(floor, ceil)

class GenshinGacha(Gacha):
    def __init__(self):
        super().__init__("Genshin Impact Gacha")
        # status
        self.last_4_star_item = 0
        self.last_5_star_item = 0
        self.last_5_star_is_up = True
        self.no_up_5_star_count = 1
        self.is_special_guarantee = False
        self.last_pulled = None
        # static
        self.item_list = [
            GachaItem(rarity=3, type="Any Garbage"),
            GachaItem(rarity=4, type="Any 4-star item"),
            GachaItem(rarity=5, type="5-star non-up"),
            GachaItem(rarity=5, type="5-star up", is_up=True),
        ]
    
    def get_current_weight(self):
        base_weight = [-1, 5100, 300, 300]  # multi by 100_000
        if self.last_5_star_item > 73:
            cur_weight = 600 + (self.last_5_star_item - 73) * 6000
            cur_weight = min(cur_weight, 100_000)
            base_weight[2] = base_weight[3] = cur_weight // 2
        if self.last_4_star_item > 8:
            cur_weight = 5100 + (self.last_4_star_item - 8) * 51000
            cur_weight = min(cur_weight, 100_000)
            base_weight[1] = cur_weight
        
        # balancing
        sum_5_star = base_weight[2] + base_weight[3]
        if base_weight[1] == 100_000 and sum_5_star != 100_000:  # if 4-star is guaranteed, then 5-star should be 0
            base_weight[2] = 0
            base_weight[3] = 0
            sum_5_star = 0
        else:
            base_weight[1] = min(100_000 - sum_5_star, base_weight[1])  # avoid overflow
        base_weight[0] = 100_000 - sum(base_weight[1:])
        assert sum(base_weight) == 100_000, f"Weight sum should be 100_000, but got {sum(base_weight)}"

        # dealing up guarantee
        if not self.last_5_star_is_up:  # last 5-star is non-up, so next 5-star must be up
            base_weight[2] = 0
            base_weight[3] = sum_5_star
        if self.last_5_star_is_up and self.no_up_5_star_count > 1:
            if self.no_up_5_star_count == 2 and self.__random__() < 0.5:  # 50% chance to get up at 2nd non-up
                base_weight[2] = 0
                base_weight[3] = sum_5_star
                self.is_special_guarantee = True  # special guarantee at 2nd non-up
            if self.no_up_5_star_count >= 3:  # guaranteed up at 3rd non-up
                base_weight[2] = 0
                base_weight[3] = sum_5_star
                self.is_special_guarantee = True  # special guarantee at 3rd non-up

        return base_weight

    def pull(self):
        self.is_special_guarantee = False  # reset special guarantee at the beginning of each pull
        weights = self.get_current_weight()
        item = self.__random_choice__(self.item_list, weights)
        # update status
        if item.rarity == 5:
            self.last_5_star_item = 0
            if item.is_up:
                if self.is_special_guarantee:
                    self.no_up_5_star_count = max(0, self.no_up_5_star_count - 2)  # reset non-up count if got up by special guarantee
                elif self.last_5_star_is_up:
                    self.no_up_5_star_count = max(0, self.no_up_5_star_count - 1)  # reset non-up count if got up in a row
                self.last_5_star_is_up = True
            else:
                self.last_5_star_is_up = False
                self.no_up_5_star_count += 1
        else:
            self.last_5_star_item += 1
        
        if item.rarity == 4:
            self.last_4_star_item = 0
        else:
            self.last_4_star_item += 1
        
        self.last_pulled = item
        return item

    def desc(self, verbose: bool = False):
        if self.last_pulled is None:
            return "No pull yet"
        desc = f"Last pulled: {self.last_pulled.rarity}-star {self.last_pulled.type}" + ("(Special Guarantee)" if self.is_special_guarantee and self.last_pulled.rarity == 5 and self.last_pulled.is_up else "")
        if verbose:
            desc += f"\n  Status: last_5_star_item={self.last_5_star_item}, last_4_star_item={self.last_4_star_item}, last_5_star_is_up={self.last_5_star_is_up}, no_up_5_star_count={self.no_up_5_star_count}, is_special_guarantee={self.is_special_guarantee}"
        return desc

    @classmethod
    def from_prev_event(cls, event_obj: "Gacha"):
        if not isinstance(event_obj, GenshinGacha):
            raise ValueError("Previous event object must be an instance of GenshinGacha")
        new_gacha = cls()
        new_gacha.last_5_star_item = event_obj.last_5_star_item
        new_gacha.last_4_star_item = event_obj.last_4_star_item
        new_gacha.last_5_star_is_up = event_obj.last_5_star_is_up
        new_gacha.no_up_5_star_count = event_obj.no_up_5_star_count
        new_gacha.is_special_guarantee = event_obj.is_special_guarantee
        return new_gacha

class EndfieldGacha(Gacha):
    def __init__(self):
        super().__init__("Arknights: Endfield Gacha")
        # status
        self.last_5_star_item = 0
        self.last_6_star_item = 0
        self.got_up_6_star = False  # for 120-pulls guarantee
        self.total_pulls = 0
        self.last_pulled = None
        self.free_pulls = 0
        self.free_pull_obj: EndfieldGacha = None
        # static
        self.item_list = [
            GachaItem(rarity=4, type="Any 4-star item"),
            GachaItem(rarity=5, type="Any 5-star item"),
            GachaItem(rarity=6, type="Any 6-star item"),
            GachaItem(rarity=6, type="Any 6-star up item", is_up=True),            
        ]
    
    def get_current_weight(self):
        base_weight = [-1, 8000, 400, 400]  # multi by 100_000
        if self.last_6_star_item > 65:
            base_5_star_weight = 800 + (self.last_6_star_item - 65) * 5_000
            if self.last_6_star_item == 80:
                base_5_star_weight = 100_000
            base_weight[1] = min(base_5_star_weight, 100_000 - base_weight[2] - base_weight[3])
            base_weight[0] = 100_000 - base_weight[1] - base_weight[2] - base_weight[3]
        if self.last_5_star_item > 9:
            base_weight[1] = 100_000
        
        if self.total_pulls >= 120 and not self.got_up_6_star:  # guaranteed 6-star up at 120-pulls if not got up 6-star yet
            base_weight[2] = 0
            base_weight[3] = 100_000
        
        # balancing
        sum_6_star = base_weight[2] + base_weight[3]
        sum_5_star = min(base_weight[1], 100_000 - sum_6_star)
        base_weight[0] = 100_000 - sum_5_star - sum_6_star
        base_weight[1] = sum_5_star

        return base_weight

    def pull(self):
        if self.total_pulls >= 30 and self.free_pulls < 10:  # isolated 10 free pulls on 30-pulls cycle
            if self.free_pull_obj is None:
                self.free_pull_obj = EndfieldGacha.from_prev_event(self)
            item = self.free_pull_obj.pull()
            self.free_pulls += 1
            return item
        
        self.total_pulls += 1
        weights = self.get_current_weight()
        item = self.__random_choice__(self.item_list, weights)
        # update status
        if item.rarity == 6:
            self.last_6_star_item = 0
            if item.is_up:
                self.got_up_6_star = True
        else:
            self.last_6_star_item += 1
        
        if item.rarity == 5:
            self.last_5_star_item = 0
        else:
            self.last_5_star_item += 1
        
        self.last_pulled = item
        return item

    def desc(self, verbose: bool = False):
        if self.last_pulled is None:
            return "No pull yet"
        desc = f"Last pulled: {self.last_pulled.rarity}-star {self.last_pulled.type}"
        if verbose:
            desc += f"\n  Status: last_6_star_item={self.last_6_star_item}, last_5_star_item={self.last_5_star_item}, got_up_6_star={self.got_up_6_star}, total_pulls={self.total_pulls}"
        return desc

    @classmethod
    def from_prev_event(cls, event_obj: "Gacha"):
        if not isinstance(event_obj, EndfieldGacha):
            raise ValueError("Previous event object must be an instance of EndfieldGacha")
        new_gacha = cls()
        new_gacha.last_6_star_item = event_obj.last_6_star_item
        new_gacha.last_5_star_item = event_obj.last_5_star_item
        return new_gacha

def main():
    endfield_gacha = EndfieldGacha()
    for idx in range(500):
        item = endfield_gacha.pull()
        if item.rarity == 6:
            print(endfield_gacha.desc(verbose=True))

if __name__ == "__main__":
    main()
