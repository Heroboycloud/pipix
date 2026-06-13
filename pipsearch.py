#!/usr/bin/env python3
"""
PyPI Terminal Search - A powerful command-line tool to search Python packages
Usage: python pypi_search.py <search_term>
Example: python pypi_search.py windows toast
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import List, Dict, Any
import time

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    DIM = '\033[2m'

class PyPISearch:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PyPI-Terminal-Search/1.0'
        })
    
    def search_packages(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search for packages on PyPI"""
        packages = []
        
        try:
            # First, try exact name match
            exact_url = f"https://pypi.org/pypi/{query}/json"
            try:
                response = self.session.get(exact_url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    info = data.get('info', {})
                    packages.append({
                        'name': info.get('name', ''),
                        'version': info.get('version', ''),
                        'description': info.get('summary', 'No description'),
                        'author': info.get('author', 'Unknown'),
                        'score': 100
                    })
            except:
                pass
            
            # Then search via PyPI's search API
            search_url = "https://pypi.org/search/"
            params = {'q': query}
            
            response = self.session.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                # Parse HTML response to extract package names
                import re
                pattern = r'/project/([^/]+)/'
                matches = re.findall(pattern, response.text)
                
                # Remove duplicates and limit
                seen = set()
                unique_packages = []
                for match in matches:
                    if match not in seen and match != query:
                        seen.add(match)
                        unique_packages.append(match)
                
                # Fetch details for each package
                for pkg_name in unique_packages[:limit]:
                    try:
                        pkg_response = self.session.get(
                            f"https://pypi.org/pypi/{pkg_name}/json",
                            timeout=3
                        )
                        if pkg_response.status_code == 200:
                            data = pkg_response.json()
                            info = data.get('info', {})
                            packages.append({
                                'name': pkg_name,
                                'version': info.get('version', ''),
                                'description': info.get('summary', 'No description')[:150],
                                'author': info.get('author', 'Unknown'),
                                'score': self._calculate_relevance(query, pkg_name, info.get('summary', ''))
                            })
                    except:
                        packages.append({
                            'name': pkg_name,
                            'version': '?',
                            'description': 'Unable to fetch details',
                            'author': 'Unknown',
                            'score': 50
                        })
                    
                    time.sleep(0.1)  # Rate limiting
            
            # Sort by relevance score
            packages.sort(key=lambda x: x['score'], reverse=True)
            return packages[:limit]
            
        except Exception as e:
            print(f"{Colors.RED}Error searching: {e}{Colors.END}")
            return []
    
    def _calculate_relevance(self, query: str, name: str, description: str) -> int:
        """Calculate relevance score for a package"""
        query_lower = query.lower()
        name_lower = name.lower()
        description_lower = description.lower()
        
        score = 0
        
        # Exact match gets high score
        if query_lower == name_lower:
            score += 100
        elif query_lower in name_lower:
            score += 50
        
        # Check for partial matches
        words = query_lower.split()
        for word in words:
            if word in name_lower:
                score += 20
            if word in description_lower:
                score += 10
        
        # Bonus for common prefixes
        if name_lower.startswith(query_lower):
            score += 30
        
        return min(score, 100)
    
    def search_by_keyword(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search packages by keyword/classifier"""
        packages = []
        
        try:
            # Use PyPI's API to search by classifier
            response = self.session.get(
                f"https://pypi.org/search/",
                params={'q': keyword},
                timeout=10
            )
            
            if response.status_code == 200:
                import re
                pattern = r'/project/([^/]+)/'
                matches = re.findall(pattern, response.text)
                
                seen = set()
                for pkg_name in matches[:limit]:
                    if pkg_name not in seen:
                        seen.add(pkg_name)
                        try:
                            pkg_response = self.session.get(
                                f"https://pypi.org/pypi/{pkg_name}/json",
                                timeout=3
                            )
                            if pkg_response.status_code == 200:
                                data = pkg_response.json()
                                info = data.get('info', {})
                                packages.append({
                                    'name': pkg_name,
                                    'version': info.get('version', ''),
                                    'description': info.get('summary', 'No description')[:150],
                                    'author': info.get('author', 'Unknown')
                                })
                        except:
                            packages.append({
                                'name': pkg_name,
                                'version': '?',
                                'description': 'Details unavailable',
                                'author': 'Unknown'
                            })
        except Exception as e:
            print(f"{Colors.RED}Error: {e}{Colors.END}")
        
        return packages
    
    def get_package_details(self, package_name: str):
        """Get detailed information about a specific package"""
        try:
            response = self.session.get(
                f"https://pypi.org/pypi/{package_name}/json",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                info = data.get('info', {})
                releases = data.get('releases', {})
                
                self.print_package_details(info, releases)
            else:
                print(f"{Colors.RED}Package '{package_name}' not found{Colors.END}")
                
        except Exception as e:
            print(f"{Colors.RED}Error fetching package details: {e}{Colors.END}")
    
    def print_package_details(self, info: Dict, releases: Dict):
        """Print detailed package information"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}📦 Package: {info.get('name', 'Unknown')}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}\n")
        
        print(f"{Colors.BOLD}Version:{Colors.END} {info.get('version', 'N/A')}")
        print(f"{Colors.BOLD}Author:{Colors.END} {info.get('author', 'N/A')}")
        if info.get('author_email'):
            print(f"{Colors.BOLD}Email:{Colors.END} {info.get('author_email')}")
        print(f"{Colors.BOLD}License:{Colors.END} {info.get('license', 'N/A')}")
        print(f"{Colors.BOLD}Python Required:{Colors.END} {info.get('requires_python', 'N/A')}")
        
        if info.get('home_page'):
            print(f"{Colors.BOLD}Homepage:{Colors.END} {info.get('home_page')}")
        
        print(f"\n{Colors.BOLD}Description:{Colors.END}")
        print(f"{Colors.DIM}{info.get('summary', 'No description available')}{Colors.END}")
        
        if info.get('description'):
            print(f"\n{Colors.BOLD}Full Description:{Colors.END}")
            desc = info.get('description', '')[:500]
            print(f"{Colors.DIM}{desc}{'...' if len(info.get('description', '')) > 500 else ''}{Colors.END}")
        
        # Show dependencies
        requires_dist = info.get('requires_dist', [])
        if requires_dist:
            print(f"\n{Colors.BOLD}📦 Dependencies:{Colors.END}")
            for dep in requires_dist[:10]:
                print(f"  • {dep}")
            if len(requires_dist) > 10:
                print(f"  ... and {len(requires_dist) - 10} more")
        
        # Show recent versions
        versions = sorted(releases.keys(), reverse=True)[:5]
        if versions:
            print(f"\n{Colors.BOLD}📅 Recent Versions:{Colors.END}")
            for version in versions:
                print(f"  • {version}")
        
        # Show download stats
        downloads = info.get('downloads', {})
        if downloads:
            print(f"\n{Colors.BOLD}📊 Download Statistics:{Colors.END}")
            print(f"  Last day: {downloads.get('last_day', 0):,}")
            print(f"  Last week: {downloads.get('last_week', 0):,}")
            print(f"  Last month: {downloads.get('last_month', 0):,}")
        
        print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
    
    def print_search_results(self, packages: List[Dict[str, Any]], query: str):
        """Print formatted search results"""
        if not packages:
            print(f"{Colors.YELLOW}No packages found for '{query}'{Colors.END}")
            return
        
        print(f"\n{Colors.BOLD}{Colors.GREEN}🔍 Search Results for '{query}':{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
        
        for i, pkg in enumerate(packages, 1):
            # Determine icon based on relevance
            icon = "⭐" if pkg.get('score', 0) > 80 else "📦"
            
            print(f"\n{Colors.BOLD}{i}. {icon} {pkg['name']}{Colors.END} {Colors.DIM}(v{pkg['version']}){Colors.END}")
            print(f"   {Colors.DIM}📝 {pkg['description'][:100]}{Colors.END}")
            print(f"   {Colors.DIM}👤 {pkg['author']}{Colors.END}")
            
            # Show relevance indicator for good matches
            if pkg.get('score', 0) > 80:
                print(f"   {Colors.GREEN}✓ High relevance match{Colors.END}")
        
        print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
        print(f"{Colors.DIM}Found {len(packages)} packages. Use 'python pypi_search.py --info <package>' for details{Colors.END}")

class InteractiveMode:
    def __init__(self):
        self.searcher = PyPISearch()
    
    def run(self):
        """Run interactive search mode"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}🐍 PyPI Interactive Search{Colors.END}")
        print(f"{Colors.DIM}Type 'quit' to exit, 'info <package>' for details{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.END}\n")
        
        while True:
            try:
                user_input = input(f"{Colors.GREEN}pypi>{Colors.END} ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print(f"{Colors.YELLOW}Goodbye!{Colors.END}")
                    break
                
                if user_input.lower().startswith('info '):
                    package = user_input[5:].strip()
                    if package:
                        self.searcher.get_package_details(package)
                    else:
                        print(f"{Colors.RED}Usage: info <package-name>{Colors.END}")
                    continue
                
                if user_input:
                    packages = self.searcher.search_packages(user_input)
                    self.searcher.print_search_results(packages, user_input)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}Goodbye!{Colors.END}")
                break
            except Exception as e:
                print(f"{Colors.RED}Error: {e}{Colors.END}")

def main():
    parser = argparse.ArgumentParser(
        description='PyPI Terminal Search - Find Python packages from command line',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pypi_search.py windows toast          # Search for packages related to Windows notifications
  python pypi_search.py --info requests        # Show detailed info about a package
  python pypi_search.py --interactive          # Start interactive search mode
  python pypi_search.py --limit 10 pandas      # Limit search results
  python pypi_search.py --exact flask          # Search for exact package name
        """
    )
    
    parser.add_argument('query', nargs='?', help='Search query')
    parser.add_argument('--info', '-i', metavar='PACKAGE', help='Show detailed information about a package')
    parser.add_argument('--limit', '-l', type=int, default=20, help='Limit number of results (default: 20)')
    parser.add_argument('--exact', '-e', action='store_true', help='Search for exact package name')
    parser.add_argument('--interactive', '-I', action='store_true', help='Start interactive search mode')
    parser.add_argument('--keyword', '-k', help='Search by keyword/classifier')
    
    args = parser.parse_args()
    
    searcher = PyPISearch()
    
    # Interactive mode
    if args.interactive:
        interactive = InteractiveMode()
        interactive.run()
        return
    
    # Show package info
    if args.info:
        searcher.get_package_details(args.info)
        return
    
    # Search by keyword
    if args.keyword:
        packages = searcher.search_by_keyword(args.keyword, args.limit)
        searcher.print_search_results(packages, f"keyword:{args.keyword}")
        return
    
    # Regular search
    if args.query:
        if args.exact:
            # Try to get exact package
            packages = searcher.search_packages(args.query, 1)
        else:
            packages = searcher.search_packages(args.query, args.limit)
        
        searcher.print_search_results(packages, args.query)
        
        # Offer to show details
        if packages:
            print(f"\n{Colors.DIM}Tip: Run 'python pypi_search.py --info {packages[0]['name']}' for details{Colors.END}")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
