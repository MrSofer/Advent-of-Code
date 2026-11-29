#include <algorithm>
#include <string>
#include <string_view>
#include <sstream>
#include <vector>
#include <unordered_set>
#include <queue>
#include <iostream>
#include <fstream>
#include <filesystem>
#include <utility>
#include <limits>
#include <cstdlib>
#include <format>

using namespace std;

namespace
{
    struct Machine
    {
        vector<bool> off_in_target;
        vector<vector<int>> buttons;
        vector<int> joltage;
    };

    struct MachineEquations
    {
        size_t amount_of_buttons, joltage_size;
        vector<int> upper_bounds, joltage;
        vector<vector<int>> coefficients;

        explicit MachineEquations(const Machine& machine)
        {
            amount_of_buttons = machine.buttons.size();
            joltage = machine.joltage;
            joltage_size = joltage.size();

            upper_bounds.assign(amount_of_buttons,numeric_limits<int>::max());
            coefficients.assign(joltage_size,vector<int>(amount_of_buttons,0));

            for (auto i = 0 ; i  < amount_of_buttons ; ++i)
            {
                for (const auto num : machine.buttons.at(i))
                {
                    upper_bounds.at(i) = min(upper_bounds.at(i),machine.joltage.at(num));
                    coefficients.at(num).at(i)++;
                }
            }
        }

        void write(ostream& out) const
        {
            auto write_size = [&](size_t n) { out.write(reinterpret_cast<const char*>(&n), sizeof(n)); };
            auto write_ints = [&](const vector<int>& v)
            {
                write_size(v.size());
                out.write(reinterpret_cast<const char*>(v.data()), v.size() * sizeof(int));
            };
            write_ints(upper_bounds);
            write_ints(joltage);
            write_size(coefficients.size());
            for (const auto& row : coefficients) write_ints(row);
        }

        void print() const
        {
            cout << "find min ";
            for (int i = 1; i < amount_of_buttons + 1; ++i)
            {
                cout << "x" << i;
                if (i < amount_of_buttons) cout << " + ";
            }
            cout << endl << "constraints: ";
            for (auto i = 1 ; i < amount_of_buttons + 1 ; ++i)
            {
                cout << "x" << i << "<=" << upper_bounds.at(i-1);
                if (i < amount_of_buttons) cout << ", ";
            }
            cout << endl;
            for (auto i = 0 ; i < joltage_size ; ++i)
            {
                bool first = true;
                for (auto j = 1 ; j < amount_of_buttons + 1 ; ++j)
                {
                    if (coefficients.at(i).at(j-1) == 1) {if (first) first = false; else cout << "+" ;cout << "x" << j;}
                }
                cout << " = " << joltage.at(i) << endl;
            }
        }
    };
}

constexpr bool DEBUG = false;
constexpr string_view PATH = "input.txt";
constexpr string_view PYTHON_PATH = "solve_joltage.py";
constexpr string_view DATA = "data.bin";
constexpr string_view SOLUTIONS = "solutions.bin";

static vector<string> get_input(const string_view path)
{
    vector<string> input;

    if (ifstream file{filesystem::path(path)}; !file.is_open())
    {
        cerr << "Error: Could not open the file " << filesystem::absolute(path) << endl;
    }
    else
    {
        string line;
        while (getline(file,line))
        {
            input.push_back(std::move(line));
        }
    }

    return input;
}

static vector<int> parse_numbers(const string& token)  // "(1,3)" or "{3,5,4,7}"
{
    vector<int> numbers;
    stringstream inner(token.substr(1, token.size() - 2));
    for (string num; getline(inner, num, ','); ) numbers.push_back(stoi(num));
    return numbers;
}

static vector<Machine> construct_machines(const vector<string>& input)
{
    vector<Machine> machines;

    for (const auto& line : input)
    {
        Machine new_machine;
        stringstream line_stream(line);
        string data;

        line_stream >> data;

        for (int i = 1; i < data.length() - 1; ++i) new_machine.off_in_target.push_back(data[i] == '.');

        while (line_stream >> data)
        {
            if (data[0] == '{') break;
            new_machine.buttons.push_back(parse_numbers(data));
        }
        new_machine.joltage = parse_numbers(data);
        machines.push_back(std::move(new_machine));
    }

    return machines;
}


static void press_button(vector<bool>& lights, const vector<int>& button)
{
    for (const auto num: button) lights.at(num) = !lights.at(num);
}

static bool is_fully_lit(const vector<bool>& state)
{
    return ranges::all_of(state, [](bool b) {return b;});
}

static int calculate_min_steps(const Machine& machine)
{
    if (is_fully_lit(machine.off_in_target)) return 0;
    int steps = 0;
    unordered_set<vector<bool>> visited;
    queue<vector<bool>> configurations_queue;
    visited.insert(machine.off_in_target);
    configurations_queue.push(machine.off_in_target);

    while (!configurations_queue.empty())
    {
        steps++;
        for (size_t k = configurations_queue.size() ; k > 0 ; --k)
        {
            vector<bool> curr_configuration = std::move(configurations_queue.front());
            configurations_queue.pop();
            for (const auto& button : machine.buttons)
            {
                press_button(curr_configuration, button);
                if (is_fully_lit(curr_configuration)) return steps;
                if (!visited.contains(curr_configuration))
                {
                    visited.insert(curr_configuration);
                    configurations_queue.push(curr_configuration);
                }
                press_button(curr_configuration,button);
            }
        }
    }
    cerr << "machine can't be solved\n";
    return -1;
}

static vector<MachineEquations> build_LP_from_machines(const vector<Machine>& machines)
{
    vector<MachineEquations> machines_lp;
    for (const auto& machine : machines) machines_lp.push_back(MachineEquations(machine));
    return machines_lp;
}

static void write_machines_to_python(const vector<MachineEquations>& machines_lp)
{
    if (ofstream out("data.bin",ios::binary); !out) {
        cerr << "Error opening file for writing.\n";
    }
    else
    {
        const auto machines_size = machines_lp.size();
        out.write(reinterpret_cast<const char*>(&machines_size),sizeof(machines_size));
        for (const auto& machine_lp : machines_lp)
        {
            machine_lp.write(out);
        }
    }
}

static vector<int> read_solutions_from_python(const string_view path)
{
    ifstream in{filesystem::path(path), ios::binary};
    if (!in)
    {
        cerr << "Error: Could not open the file " << filesystem::absolute(path) << endl;
        return {};
    }

    size_t n = 0;
    in.read(reinterpret_cast<char*>(&n),sizeof(n));
    vector<int> solutions(n);
    in.read(reinterpret_cast<char*>(solutions.data()), n * sizeof(int));
    if (!in) cerr << "Error: " << path << " ended early" << endl;
    return solutions;
}

int main()
{

    const auto& input = get_input(PATH);
    if constexpr (DEBUG)
    {
        for (const auto& line : input)
        {
            cout << line << endl;
        }

        cout << endl;
    }

    const vector<Machine>& machines = construct_machines(input);
    const vector<MachineEquations>& machines_lp = build_LP_from_machines(machines);
    write_machines_to_python(machines_lp);
    const string command = format(R"(""C:/Users/Private/AppData/Local/Programs/Python/Python313/python.exe" {} {} {}")", PYTHON_PATH ,DATA,SOLUTIONS);
    if (const int exit_code = system(command.c_str()); exit_code != 0) {
        cerr << "Script failed with code: " << exit_code << "\n";
        return 1;
    }
    const vector<int> solutions = read_solutions_from_python(SOLUTIONS);
    if (solutions.size() != machines.size())
    {
        cerr << "Machines Solutions size offset:\n";
        return 1;
    }
    if constexpr (DEBUG)
    {
        for (auto ind = 0 ; ind < machines.size() ; ++ind)
    {
        cout << "Machine " << ind << ":" << endl;
        cout << "lights: [";
        for (const auto light : machines.at(ind).off_in_target) cout << light << ",";
        cout << "]" << endl << "buttons: ";
        for (const auto& button : machines.at(ind).buttons)
        {
            cout << "(";
            for (const auto fuse : button) cout << fuse << ",";
            cout << ") ";
        }
        cout << endl << "joltage: {";
        for (const auto jolt : machines.at(ind).joltage) cout << jolt << ',';
        cout << "}" << endl << "converted into linear program:" << endl;
        machines_lp.at(ind).print();
    }
    cout << endl;
    }
    int lights_total = 0, joltage_total = 0;
    for (size_t idx = 0 ; idx < machines.size() ; ++idx)
    {
        const int light_steps = calculate_min_steps(machines[idx]);
        const int joltage_steps = solutions.at(idx);
        if constexpr (DEBUG)
        {
            cout << "min amount of light steps for machines[" << idx << "] is " << light_steps << endl << endl;
            cout << "min amount of joltage steps for machines[" << idx << "] is " << joltage_steps << endl << endl;
        }
        lights_total += light_steps;
        joltage_total+= joltage_steps;
    }
    cout << "in total it takes " << lights_total << " presses to light all the machines up" << endl;
    cout << "in total it takes " << joltage_total << " presses to configure the joltage levels in all of the machines";
    return 0;
}