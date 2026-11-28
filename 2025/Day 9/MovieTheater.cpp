#include "MovieTheater.h"

#include <cstdlib>
#include <algorithm>
#include <string>
#include <vector>
#include <set>
#include <queue>
#include <iostream>
#include <fstream>
#include <sstream>


using namespace std;

namespace
{
    struct Point
    {
        long long x = 0,y = 0;
        bool operator==(const Point& other) const = default;
    };

    struct Grid
    {
        long long width,height;
        vector<vector<char>> data;
        Grid(const long long width,const long long height) : width(width), height(height), data(width,vector<char>(height,'.')) {}

        void print() const
        {
            for (long long i = 0; i < height; ++i)
            {
                for (long long j = 0; j < width; ++j)
                {
                    cout << data.at(j).at(i);
                }
                cout << endl;
            }
        }
    };
}

constexpr string_view PATH = "input.txt";

static vector<string> get_input(const string& path)
{
    vector<string> input;

    if (ifstream file(path); !file.is_open())
    {
        cerr << "Error: Could not open the file" << endl;
    }
    else
    {
        string line;
        while (getline(file,line))
        {
            input.push_back(line);
        }
    }

    return input;
}

static vector<Point> parse_points(const vector<string>& input)
{
    vector<Point> points;

    for (const string& line : input)
    {
        stringstream line_stream(line);
        string coordinate;

        getline(line_stream,coordinate,',');
        const long long x = stoll(coordinate);
        getline(line_stream,coordinate,',');
        const long long y = stoll(coordinate);

        points.push_back(Point(x,y));
    }

    return points;
}

static set<long long> distinct_values(const vector<Point>& points, auto key)
{
    set<long long> ret;
    for (const auto& point : points)
    {
        ret.insert(key(point));
    }
    return ret;
}

static vector<Point> compress_points(const vector<Point>& points)
{
    set<long long> xs = distinct_values(points, [](const Point& p) {return p.x;});
    set<long long> ys = distinct_values(points, [](const Point& p) {return p.y;});

    vector<long long> xs_sorted(xs.begin(),xs.end());
    vector<long long> ys_sorted(ys.begin(),ys.end());

    auto compress = [](const vector<long long>& sorted, long long v)
    {
        return 2 * (ranges::lower_bound(sorted, v) - sorted.begin()) + 1;
    };

    vector<Point> compressed_points;

    for (const auto& [x, y]: points)
    {
        compressed_points.push_back(
            Point(
                compress(xs_sorted,x),
                compress(ys_sorted,y)
                ));
    }

    return compressed_points;
}

static Grid build_grid(const vector<Point>& compressed_points)
{

    long long width = 0, height = 0;

    for (auto [x,y] : compressed_points)
    {
        width = max(width,x+2);
        height = max(height, y+2);
    }

    Grid grid(width,height);

    for (auto [x,y] : compressed_points)
    {
        grid.data.at(x).at(y) = '#';
    }

    return grid;
}

static void paint_edges(Grid& grid)
{

    auto paint_cells = [](const long long length, auto cell_at)
    {
        bool inside = false;

        for (long long k = 0; k < length; ++k)
        {
            if (char& cell = cell_at(k); cell == '#') inside = !inside;
            else if (inside) cell = 'X';
        }

    };

    for (long long i = 0; i < grid.width; ++i)
    {
        paint_cells(grid.height, [&](long long j) -> char& {return grid.data.at(i).at(j);});
    }

    for (long long j = 0; j < grid.height; ++j)
    {
        paint_cells(grid.width, [&](long long i) -> char& {return grid.data.at(i).at(j);});
    }
}

static void paint_inside(Grid& grid)
{
    const Point start(grid.width-1,grid.height-1); // this is a margin cell, so it is guaranteed to be outside.
    queue<Point> to_visit;
    to_visit.push(start);
    grid.data.at(start.x).at(start.y) = 'o';

    while (!to_visit.empty())
    {
        Point curr_point = to_visit.front();
        to_visit.pop();

        Point neighbors[] = {Point(curr_point.x-1,curr_point.y),Point(curr_point.x+1,curr_point.y),
            Point(curr_point.x,curr_point.y-1),Point(curr_point.x,curr_point.y+1),};

        for (const Point& neighbor : neighbors)
        {
            if (0<=neighbor.x && neighbor.x<=grid.width-1
                    && 0<=neighbor.y && neighbor.y<=grid.height-1
                    && grid.data.at(neighbor.x).at(neighbor.y) == '.') {grid.data.at(neighbor.x).at(neighbor.y) = 'o'; to_visit.push(neighbor);}
        }
    }

    for (long long i = 0; i < grid.width; ++i)
    {
        for (long long j = 0; j < grid.height; ++j)
        {
            if (auto point = Point(i,j); grid.data.at(i).at(j) == '.') grid.data.at(i).at(j) = 'X';
        }
    }
}

/*we only need to check the borders of rectangle, since with the way we built things, this ensures the entire rectangle is properly painted*/
static bool rectangle_is_colored(const Grid& grid, const Point& p, const Point& q)
{
    const Point a(min(p.x,q.x),min(p.y,q.y));
    const Point b(max(p.x,q.x),max(p.y,q.y));

    for (long long i = a.x ; i <= b.x ; ++i)
    {
        if (grid.data.at(i).at(a.y) == 'o' || grid.data.at(i).at(b.y) == 'o')
        {
            return false;
        }
    }

    for (long long j = a.y ; j <= b.y ; ++j)
    {
        if (grid.data.at(a.x).at(j) == 'o' || grid.data.at(b.x).at(j) == 'o')
        {
            return false;
        }
    }

    return true;
}

static long long calculate_area(const Point& a, const Point& b)
{
    return (abs(a.x - b.x)+1) * (abs(a.y - b.y)+1);
}

static long long calculate_max_area(const vector<Point>& points,const vector<Point>& compressed_points, const Grid& grid, const bool need_to_verify = false)
{
    long long max_area = 0;

    for (size_t i = 0 ; i < compressed_points.size() ; ++i)
    {
        for (size_t j = i+1 ; j < compressed_points.size() ; ++j)
        {
            if (!need_to_verify || rectangle_is_colored(grid,compressed_points.at(i),compressed_points.at(j)))
                max_area = max(max_area
                    ,calculate_area(
                        points.at(i),
                        points.at(j)
                        ));
        }
    }

    return max_area;
}

int main()
{
    const vector<string> input = get_input(PATH.data());
    const vector<Point> points = parse_points(input);
    const vector<Point> compressed_points = compress_points(points);
    Grid grid = build_grid(compressed_points);
    paint_edges(grid);
    paint_inside(grid);
    const long long maximum_area = calculate_max_area(points,compressed_points,grid);
    const long long maximum_inside_area = calculate_max_area(points,compressed_points,grid,true);


    cout << "largest area of any rectangle we can make: " << maximum_area << endl;
    cout << "largest area of any rectangle we can make using only red and green tiles: " << maximum_inside_area << endl;

    return 0;
}