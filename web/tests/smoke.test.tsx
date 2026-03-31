import React from "react";
import { render, screen } from "@testing-library/react";

import HomePage from "@/app/page";

it("renders the product shell", () => {
  render(<HomePage />);

  expect(screen.getByRole("heading", { name: "My Feed" })).toBeInTheDocument();
});
