package database

import (
	"context"
	"log"
	"time"

	"web-automation-dashboard/models"

	"go.mongodb.org/mongo-driver/bson"
	"go.mongodb.org/mongo-driver/bson/primitive"
	"go.mongodb.org/mongo-driver/mongo"
)

// projectSeed bundles a project definition with its test cases.
type projectSeed struct {
	Project models.Project
	Cases   []caseInput
}

type caseInput struct {
	Name        string
	Identifier  string
	Description string
}

// seedData defines all projects and their cases.
// Directory maps to the automation/projects/<directory>/tests.py slug.
var seedData = []projectSeed{
	{
		Project: models.Project{
			Name:      "Practice Test Login",
			BaseURL:   "https://practicetestautomation.com/practice-test-login/",
			Directory: "practice_test_login",
		},
		Cases: []caseInput{
			{
				Name:        "Valid Login",
				Identifier:  "run_valid_login",
				Description: "Logs in with correct credentials and verifies success heading.",
			},
			{
				Name:        "Invalid Login Shows Error",
				Identifier:  "run_invalid_login",
				Description: "Submits wrong password and checks for error message.",
			},
		},
	},
	{
		Project: models.Project{
			Name:      "The-Internet Login",
			BaseURL:   "https://the-internet.herokuapp.com/login",
			Directory: "the_internet_login",
		},
		Cases: []caseInput{
			{
				Name:        "Valid Login",
				Identifier:  "run_valid_login",
				Description: "Logs in as tomsmith and verifies flash success message.",
			},
			{
				Name:        "Invalid Login Shows Error",
				Identifier:  "run_invalid_login",
				Description: "Submits wrong password and checks for invalid-credentials flash.",
			},
		},
	},
	{
		Project: models.Project{
			Name:      "SauceDemo",
			BaseURL:   "https://www.saucedemo.com/",
			Directory: "saucedemo",
		},
		Cases: []caseInput{
			{
				Name:        "TC-01: Standard User Login",
				Identifier:  "run_standard_login",
				Description: "Standard user logs in successfully and reaches /inventory.html.",
			},
			{
				Name:        "TC-02: Locked-Out User Cannot Login",
				Identifier:  "run_locked_out_user",
				Description: "Verifies access is correctly denied for locked_out_user with the expected error message.",
			},
			{
				Name:        "TC-03: Problem User Product Images Display",
				Identifier:  "run_problem_user_images",
				Description: "Checks that problem_user product images are detected as broken (all same src).",
			},
			{
				Name:        "TC-04: Add Item to Cart",
				Identifier:  "run_add_to_cart",
				Description: "Standard user adds the first product to cart; badge shows 1.",
			},
		},
	},
	{
		Project: models.Project{
			Name:      "Automation Exercise",
			BaseURL:   "https://www.automationexercise.com/",
			Directory: "automation_exercise",
		},
		Cases: []caseInput{
			{
				Name:        "TC-AE-01: Invalid Login Error Message",
				Identifier:  "run_invalid_login",
				Description: "Verifies 'Your email or password is incorrect!' appears on bad credentials.",
			},
			{
				Name:        "TC-AE-02: Duplicate Email Signup Rejected",
				Identifier:  "run_duplicate_email_signup",
				Description: "Verifies the site correctly rejects registration with an already-used email.",
			},
			{
				Name:        "TC-AE-03: Product Search",
				Identifier:  "run_product_search",
				Description: "Valid keyword returns results; nonsense keyword returns zero.",
			},
			{
				Name:        "TC-AE-04: Newsletter Subscription Message",
				Identifier:  "run_newsletter_subscription",
				Description: "Newsletter form shows 'You have been successfully subscribed!' after submit.",
			},
		},
	},
}

// Seed inserts all projects and their cases if they do not already exist.
// Safe to call on every startup — skips anything already present.
func Seed() {
	ctx := context.Background()
	projectsColl := Collection.Database().Collection("projects")
	casesColl := Collection.Database().Collection("cases")

	for _, entry := range seedData {
		p := entry.Project

		// --- Upsert project (skip if name already exists) ---
		var existing models.Project
		err := projectsColl.FindOne(ctx, bson.M{"name": p.Name}).Decode(&existing)
		if err == nil {
			log.Printf("[Seeder] Project '%s' already exists (id=%s), checking cases...\n", p.Name, existing.ID.Hex())
			seedCases(ctx, casesColl, existing.ID, entry.Cases)
			continue
		}

		p.ID = primitive.NewObjectID()
		p.CreatedAt = time.Now()
		p.UpdatedAt = time.Now()

		if _, err = projectsColl.InsertOne(ctx, p); err != nil {
			log.Printf("[Seeder] Failed to insert project '%s': %v\n", p.Name, err)
			continue
		}
		log.Printf("[Seeder] Inserted project '%s' (%s)\n", p.Name, p.ID.Hex())
		seedCases(ctx, casesColl, p.ID, entry.Cases)
	}
}

// seedCases inserts cases for a project, skipping any whose identifier already exists.
func seedCases(ctx context.Context, coll *mongo.Collection, projectID primitive.ObjectID, cases []caseInput) {
	for _, c := range cases {
		var existing models.ProjectCase
		err := coll.FindOne(ctx, bson.M{
			"projectId":  projectID,
			"identifier": c.Identifier,
		}).Decode(&existing)

		if err == nil {
			// already seeded
			continue
		}

		pc := models.ProjectCase{
			ID:          primitive.NewObjectID(),
			ProjectID:   projectID,
			Name:        c.Name,
			Identifier:  c.Identifier,
			Description: c.Description,
			CreatedAt:   time.Now(),
		}

		if _, err = coll.InsertOne(ctx, pc); err != nil {
			log.Printf("[Seeder]   FAILED to insert case '%s': %v\n", c.Name, err)
		} else {
			log.Printf("[Seeder]   + Inserted case '%s'\n", c.Name)
		}
	}
}
