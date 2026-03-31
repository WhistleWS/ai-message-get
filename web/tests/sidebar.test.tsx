import React from "react";
import { render, screen } from "@testing-library/react";

import Sidebar from "@/components/sidebar";

it("renders Daily.dev-like navigation", () => {
  render(<Sidebar />);

  expect(screen.getByText("My Feed")).toBeInTheDocument();
  expect(screen.getByText("Trending")).toBeInTheDocument();
  expect(screen.getByText("Recent")).toBeInTheDocument();
  expect(screen.getByText("Bookmarks")).toBeInTheDocument();
});
