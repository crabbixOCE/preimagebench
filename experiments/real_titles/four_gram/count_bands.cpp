#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

// Arthur's little-endian binary DFA, as compiled on Crabbix.
struct Arc {
    uint16_t cost, token, next, padding;
};
struct State {
    uint16_t stop, backoff, bitmap, edge_count;
    uint32_t edge_offset;
};
static_assert(sizeof(Arc) == 8 && sizeof(State) == 12);

template<class T>
std::vector<T> read_array(std::ifstream& input, size_t length) {
    std::vector<T> data(length);
    if (!input.read(reinterpret_cast<char*>(data.data()), length * sizeof(T))) {
        throw std::runtime_error("Truncated DFA");
    }
    return data;
}

struct DFA {
    std::vector<Arc> unigrams, edges;
    std::vector<State> states;
    std::vector<uint32_t> bitmaps;
    std::vector<int> token_rank;
    size_t bitmap_words;

    explicit DFA(const char* path) {
        std::ifstream file(path, std::ios::binary);
        const auto header = read_array<uint32_t>(file, 8);
        if (header[0] != 0x34474446 || header[6] != 256) {
            throw std::runtime_error("Unexpected DFA format");
        }
        for (size_t i = 0; i < header[1]; ++i) {
            const int size = file.get();
            if (size < 1) throw std::runtime_error("Invalid vocabulary entry");
            file.ignore(size);
        }
        bitmap_words = header[5];
        unigrams = read_array<Arc>(file, header[1]);
        bitmaps = read_array<uint32_t>(file, header[4] * bitmap_words);
        states = read_array<State>(file, header[2]);
        edges = read_array<Arc>(file, header[3]);
        token_rank.resize(unigrams.size());
        for (size_t i = 0; i < unigrams.size(); ++i) token_rank.at(unigrams[i].token) = i;
        if (std::any_of(unigrams.begin(), unigrams.end(), [](const Arc& arc) { return arc.cost == 0; })) {
            throw std::runtime_error("Counting requires positive unigram Q8 costs");
        }
        // Q8 rounds very likely seen edges to zero. Check that they still form a DAG,
        // so dependencies decrease either the remaining budget or the zero-edge rank.
        std::vector<int> indegree(states.size());
        for (const auto& edge : edges) {
            if (edge.cost == 0) ++indegree[edge.next];
        }
        std::vector<size_t> ready;
        for (size_t i = 0; i < states.size(); ++i) {
            if (indegree[i] == 0) ready.push_back(i);
        }
        for (size_t i = 0; i < ready.size(); ++i) {
            const auto& state = states[ready[i]];
            for (size_t j = state.edge_offset; j < state.edge_offset + state.edge_count; ++j) {
                const auto& edge = edges[j];
                if (edge.cost == 0 && --indegree[edge.next] == 0) ready.push_back(edge.next);
            }
        }
        if (ready.size() != states.size()) {
            throw std::runtime_error("DFA has a zero-cost cycle. Counting needs a length bound");
        }
    }

    bool seen(const State& state, int rank) const {
        const size_t index = state.bitmap * bitmap_words + rank / 32;
        return (bitmaps[index] >> (rank % 32)) & 1U;
    }
};

using Count = uint64_t;
using Clock = std::chrono::steady_clock;
struct Deadline {};

void add(Count& total, Count delta) {
    if (delta >= std::numeric_limits<Count>::max() - total) {
        throw std::overflow_error("Candidate count overflow");
    }
    total += delta;
}

class Counter {
    const DFA& dfa;
    const int max_cost;
    const Clock::time_point deadline;
    std::vector<int> min_cost, unigram_order;
    std::vector<std::unique_ptr<Count, decltype(&std::free)>> memo;
    std::vector<Count> fallback_memo;
    uint64_t visits = 0;

    void check_deadline() {
        if ((++visits & 4095) == 0 && Clock::now() >= deadline) throw Deadline{};
    }

    void sort_unigrams() {
        std::sort(unigram_order.begin(), unigram_order.end(), [&](int a, int b) {
            return unigram_completion(a) < unigram_completion(b);
        });
    }

    int unigram_completion(int rank) const {
        const auto& arc = dfa.unigrams[rank];
        return arc.cost + min_cost[arc.next];
    }

    void shortest_paths() {
        // Relax against direct STOP and each non-STOP transition to a cheaper suffix.
        for (size_t i = 0; i < dfa.states.size(); ++i) min_cost[i] = dfa.states[i].stop;
        bool changed;
        do {
            sort_unigrams();
            changed = false;
            auto costs = min_cost;
            for (size_t i = 0; i < dfa.states.size(); ++i) {
                check_deadline();
                const auto& state = dfa.states[i];
                int best = min_cost[i];
                for (size_t j = state.edge_offset; j < state.edge_offset + state.edge_count; ++j) {
                    const auto& edge = dfa.edges[j];
                    best = std::min(best, edge.cost + min_cost[edge.next]);
                }
                for (int rank : unigram_order) {
                    const int cost = state.backoff + unigram_completion(rank);
                    if (cost >= best) break;
                    if (!dfa.seen(state, rank)) {
                        best = cost;
                        break;
                    }
                }
                costs[i] = best;
                changed |= best < min_cost[i];
            }
            min_cost.swap(costs);
        } while (changed);
    }

    Count all_unigrams(int remaining) {
        if (remaining < unigram_completion(unigram_order.front())) return 0;
        Count& saved = fallback_memo[remaining];
        if (saved) return saved - 1;
        check_deadline();
        Count total = 0;
        for (int rank : unigram_order) {
            if (unigram_completion(rank) > remaining) break;
            const auto& unigram = dfa.unigrams[rank];
            add(total, completions(unigram.next, remaining - unigram.cost));
        }
        saved = total + 1;
        return total;
    }

    Count completions(int index, int remaining) {
        if (remaining < min_cost[index]) return 0;
        auto& row = memo[index];
        if (!row) {
            row.reset(static_cast<Count*>(std::calloc(max_cost - min_cost[index] + 1, sizeof(Count))));
            if (!row) throw std::bad_alloc();
        }
        Count& saved = row.get()[remaining - min_cost[index]];
        if (saved) return saved - 1;
        check_deadline();
        const auto& state = dfa.states[index];
        Count total = count_edges(state, remaining);
        add(total, state.stop <= remaining);
        saved = total + 1;
        return total;
    }

    Count count_edges(const State& state, int remaining) {
        const int fallback_budget = remaining - state.backoff;
        Count total = all_unigrams(fallback_budget);
        const bool has_fallback_candidates = total != 0;
        for (size_t i = state.edge_offset; i < state.edge_offset + state.edge_count; ++i) {
            const auto& edge = dfa.edges[i];
            if (has_fallback_candidates) {
                // The global fallback includes these tokens. Replace each with its seen edge.
                const auto& unigram = dfa.unigrams[dfa.token_rank[edge.token]];
                total -= completions(unigram.next, fallback_budget - unigram.cost);
            }
            add(total, completions(edge.next, remaining - edge.cost));
        }
        return total;
    }

public:
    Counter(const DFA& model, int budget, Clock::time_point end)
        : dfa(model), max_cost(budget), deadline(end), min_cost(dfa.states.size()),
          unigram_order(dfa.unigrams.size()), fallback_memo(budget + 1) {
        memo.reserve(dfa.states.size());
        for (size_t i = 0; i < dfa.states.size(); ++i) memo.emplace_back(nullptr, &std::free);
        std::iota(unigram_order.begin(), unigram_order.end(), 0);
        shortest_paths();
    }

    Count count(int budget) {
        // The benchmark concerns nonempty titles. All further states can take STOP.
        return count_edges(dfa.states.front(), budget);
    }
};

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("Usage: count_bands DFA MAX_Q8 SECONDS");
        const int budget = std::stoi(argv[2]);
        const int seconds = std::stoi(argv[3]);
        if (budget < 0 || seconds <= 0) throw std::runtime_error("Invalid budget or deadline");
        const auto start = Clock::now();
        try {
            const DFA dfa(argv[1]);
            Counter counter(dfa, budget, start + std::chrono::seconds(seconds));
            // Intermediate exact bands also give lower bounds if the final band times out.
            int band = std::min(budget, 30 * 256);
            for (;;) {
                const auto count = counter.count(band);
                const double elapsed = std::chrono::duration<double>(Clock::now() - start).count();
                std::cout << band << ' ' << count << ' ' << elapsed << std::endl;
                if (band == budget) break;
                band = std::min(budget, band + 2 * 256);
            }
        } catch (const Deadline&) {
            std::cout << "timeout" << std::endl;
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
