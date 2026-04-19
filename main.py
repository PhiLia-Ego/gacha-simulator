from gacha import GenshinGacha, EndfieldGacha

def genshin_pull_to_full():
    pulled_up = 0
    total_pulls = 0
    gacha = GenshinGacha()
    while pulled_up < 7:
        item = gacha.pull()
        total_pulls += 1
        if item.rarity == 5 and item.is_up:
            pulled_up += 1
    return total_pulls

def endfield_pull_to_full():
    pulled_up = 0
    gacha = EndfieldGacha()
    while pulled_up < 6:
        item = gacha.pull()
        if item.rarity == 6 and item.is_up:
            pulled_up += 1
        if gacha.total_pulls % 240 == 0:
            pulled_up += 1  # extra 6-star up at 240-pulls
    return gacha.total_pulls

def endfield_special_pull_strategy():
    total_pulls_limit = 10000
    # 30-120 cycle
    pulled_ups = 0
    gacha = EndfieldGacha()
    event = 0
    total_pulls = 0
    while True:
        if event % 2 == 0:
            this_pull_count = min(30, total_pulls_limit - total_pulls)
            if this_pull_count == 30:
                this_pull_count += 10  # add 10 free pulls on 30-pulls cycle
        else:
            this_pull_count = min(120, total_pulls_limit - total_pulls)
            if this_pull_count >= 30:
                this_pull_count += 10  # add 10 free pulls on 30-pulls cycle
        for idx in range(this_pull_count):
            item = gacha.pull()
            if item.rarity == 6 and item.is_up:
                pulled_ups += 1
                if idx >= 60:  # if got up 6-star after 60 pulls, we can consider it as "early" and switch to next event immediately to maximize free pulls on next event
                    break
        total_pulls += gacha.total_pulls  # use total_pulls from gacha instance to account for free pulls
        assert total_pulls <= total_pulls_limit, f"Total pulls exceeded limit: {total_pulls} > {total_pulls_limit}"
        if total_pulls == total_pulls_limit:
            break
        if gacha.total_pulls >= 60:
            total_pulls -= 10  # another free 10-pulls for next event
        gacha = gacha.to_next_event()  # create new Gacha instance for next event
        event += 1
    cycle_got_ups = pulled_ups

    # regular pull_to_up strategy for comparison
    pulled_ups = 0
    gacha = EndfieldGacha()
    total_pulls = 0
    while True:
        assert total_pulls + gacha.total_pulls <= total_pulls_limit, f"Total pulls exceeded limit: {total_pulls} > {total_pulls_limit}"
        if total_pulls + gacha.total_pulls == total_pulls_limit:
            break
        item = gacha.pull()
        if item.rarity == 6 and item.is_up:
            total_pulls += gacha.total_pulls  # use total_pulls from gacha instance to account for free pulls
            if gacha.total_pulls >= 60:
                total_pulls -= 10  # another free 10-pulls for next event
            pulled_ups += 1
            gacha = gacha.to_next_event()  # create new Gacha instance for next event
    regular_got_ups = pulled_ups

    print(f"Cycle strategy got {cycle_got_ups} and regular strategy got {regular_got_ups}")


def main():
    print("Simulating Genshin Gacha pulls until 7 up 5-star items are pulled...")
    history = [genshin_pull_to_full() for _ in range(10)]
    print(f"Average pulls needed: {sum(history) / len(history):.2f}, History: {history}")
    print("\nSimulating Endfield Gacha pulls until 6 up 6-star items are pulled...")
    history = [endfield_pull_to_full() for _ in range(10)]
    print(f"Average pulls needed: {sum(history) / len(history):.2f}, History: {history}")
    print("\nSimulating Endfield Gacha with special pull strategy...")
    endfield_special_pull_strategy()

if __name__ == "__main__":
    main()
